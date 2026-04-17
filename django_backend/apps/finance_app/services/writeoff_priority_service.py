"""
核销优先级控制服务
实现货款→验收款→质保金的核销优先级逻辑
"""

from decimal import Decimal, ROUND_HALF_UP
from typing import List, Dict, Tuple
from django.db import transaction
from django.utils import timezone
from apps.finance_app.models import (
    PrepaymentWriteOff, ContractAmendment, SalesContract, Payment,
    CustomerPaymentRatio
)
from apps.users.models import User


class WriteOffPriorityService:
    """
    核销优先级控制服务类
    
    核销优先级规则：
    1. 货款 (material) - 优先级 1
    2. 验收款 (acceptance) - 优先级 2  
    3. 质保金 (warranty) - 优先级 3
    """
    
    # 核销优先级映射
    PRIORITY_MAPPING = {
        'prepayment': 0,    # 预付款 - 最高优先级
        'material': 1,      # 备料款
        'arrival': 2,       # 到货款
        'acceptance': 3,    # 验收款
        'warranty': 4,      # 质保金
    }
    
    # 优先级名称映射
    PRIORITY_NAMES = {
        0: '预付款',
        1: '备料款',
        2: '到货款',
        3: '验收款', 
        4: '质保金'
    }
    
    def __init__(self):
        """初始化服务"""
        pass
    
    def get_priority_order(self, payment_type: str) -> int:
        """
        根据付款类型获取优先级
        
        Args:
            payment_type: 付款类型（prepayment, material, arrival, acceptance, warranty）
            
        Returns:
            int: 优先级（数字越小优先级越高）
        """
        return self.PRIORITY_MAPPING.get(payment_type, 99)  # 默认返回99（最低优先级）
    
    def calculate_writeoff_priority(self, contract_amendment: ContractAmendment, 
                                  excess_amount: Decimal) -> List[Dict]:
        """
        计算核销优先级分配
        
        Args:
            contract_amendment: 合同变更记录
            excess_amount: 超额金额
            
        Returns:
            List[Dict]: 按优先级排序的核销分配列表
        """
        contract = SalesContract.objects.filter(contract_no=contract_amendment.contract_no).first()
        
        # 获取合同的付款比例配置
        payment_ratios = self._get_payment_ratios(contract)
        
        # 计算各类型应核销金额
        writeoff_allocations = []
        remaining_amount = excess_amount
        
        # 按优先级顺序处理：货款 -> 验收款 -> 质保金
        for payment_type in ['material', 'acceptance', 'warranty']:
            if remaining_amount <= 0:
                break
                
            ratio = payment_ratios.get(payment_type, Decimal('0'))
            if ratio <= 0:
                continue
                
            # 计算该类型的核销金额
            type_amount = excess_amount * (ratio / Decimal('100'))
            actual_amount = min(type_amount, remaining_amount)
            
            if actual_amount > 0:
                writeoff_allocations.append({
                    'payment_type': payment_type,
                    'priority_order': self.PRIORITY_MAPPING[payment_type],
                    'priority_name': self.PRIORITY_NAMES[self.PRIORITY_MAPPING[payment_type]],
                    'ratio': ratio,
                    'allocated_amount': actual_amount,
                    'remaining_amount': remaining_amount - actual_amount
                })
                
                remaining_amount -= actual_amount
        
        return writeoff_allocations
    
    def calculate_writeoff_priority_with_material(self, contract_amendment: ContractAmendment, 
                                                  excess_amount: Decimal, material_amount: Decimal) -> List[Dict]:
        """
        计算核销优先级分配（优先核销本次发货的货款）
        
        逻辑修正(2024-12-29):
        1. 将本次发货金额按合同比例拆分为：到货款应收、验收款应收、质保金应收
        2. 超额预付款依次抵扣这三部分
        3. 如果抵扣完本批次所有款项仍有剩余，则按比例分配给未来的款项
        
        Args:
            contract_amendment: 合同变更记录
            excess_amount: 超额金额
            material_amount: 本次发货的货款金额
            
        Returns:
            List[Dict]: 按优先级排序的核销分配列表
        """
        contract = SalesContract.objects.filter(contract_no=contract_amendment.contract_no).first()

        def _q(value: Decimal) -> Decimal:
            """
            金额统一保留2位小数，避免因精度/入库四舍五入导致分配结果异常
            """
            if value is None:
                return Decimal('0.00')
            return Decimal(str(value)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        
        # 获取合同的付款比例配置
        payment_ratios = self._get_payment_ratios(contract)
        
        # 1. 计算本次发货产生的各阶段理论应收上限
        # 注意：这里使用get获取比例，默认使用标准比例
        r_arrival = payment_ratios.get('arrival', Decimal('30.00')) / Decimal('100')     # 到货款
        r_acceptance = payment_ratios.get('acceptance', Decimal('30.00')) / Decimal('100') # 验收款
        r_warranty = payment_ratios.get('warranty', Decimal('10.00')) / Decimal('100')     # 质保金
        
        material_amount = _q(material_amount)

        # 计算本批次各款项的应收金额
        batch_arrival_due = _q(material_amount * r_arrival)
        batch_acceptance_due = _q(material_amount * r_acceptance)
        batch_warranty_due = _q(material_amount * r_warranty)
        
        writeoff_allocations = []
        remaining_amount = _q(excess_amount)
        
        # 2. 依次抵扣本批次应收
        
        # 2.1 抵扣到货款 (Arrival/Material)
        if remaining_amount > 0 and batch_arrival_due > 0:
            amount = _q(min(remaining_amount, batch_arrival_due))
            if amount > 0:
                writeoff_allocations.append({
                    'payment_type': 'arrival',
                    'priority_order': self.PRIORITY_MAPPING['arrival'],
                    'priority_name': '到货款',
                    'ratio': Decimal('0'), # 动态计算，暂不关注
                    'allocated_amount': amount,
                    'remaining_amount': _q(remaining_amount - amount)
                })
                remaining_amount = _q(remaining_amount - amount)

        # 2.2 抵扣验收款 (Acceptance)
        if remaining_amount > 0 and batch_acceptance_due > 0:
            amount = _q(min(remaining_amount, batch_acceptance_due))
            if amount > 0:
                writeoff_allocations.append({
                    'payment_type': 'acceptance',
                    'priority_order': self.PRIORITY_MAPPING['acceptance'],
                    'priority_name': '验收款',
                    'ratio': Decimal('0'),
                    'allocated_amount': amount,
                    'remaining_amount': _q(remaining_amount - amount)
                })
                remaining_amount = _q(remaining_amount - amount)
                
        # 2.3 抵扣质保金 (Warranty)
        if remaining_amount > 0 and batch_warranty_due > 0:
            amount = _q(min(remaining_amount, batch_warranty_due))
            if amount > 0:
                writeoff_allocations.append({
                    'payment_type': 'warranty',
                    'priority_order': self.PRIORITY_MAPPING['warranty'],
                    'priority_name': '质保金',
                    'ratio': Decimal('0'),
                    'allocated_amount': amount,
                    'remaining_amount': _q(remaining_amount - amount)
                })
                remaining_amount = _q(remaining_amount - amount)
        
        # 3. 如果还有剩余 (说明超额预付 > 本次发货总值)
        # 按照用户要求：“剩余部分核销到货款、验收款、质保金”
        # 此时将剩余部分按比例分配给未来的款项
        if remaining_amount > 0:
            # 计算总比例用于分配
            total_ratio = r_arrival + r_acceptance + r_warranty
            
            if total_ratio > 0:
                # 临时保存剩余金额用于分配
                distributable_amount = remaining_amount
                
                # 分配给到货款
                if r_arrival > 0:
                    amount = _q(distributable_amount * (r_arrival / total_ratio))
                    amount = _q(min(amount, remaining_amount)) # 防止精度误差溢出
                    if amount > 0:
                        writeoff_allocations.append({
                            'payment_type': 'arrival',
                            'priority_order': self.PRIORITY_MAPPING['arrival'],
                            'priority_name': '到货款(溢出)',
                            'ratio': Decimal('0'),
                            'allocated_amount': amount,
                            'remaining_amount': _q(remaining_amount - amount)
                        })
                        remaining_amount = _q(remaining_amount - amount)
                
                # 分配给验收款
                if r_acceptance > 0 and remaining_amount > 0:
                    amount = _q(distributable_amount * (r_acceptance / total_ratio))
                    amount = _q(min(amount, remaining_amount))
                    if amount > 0:
                        writeoff_allocations.append({
                            'payment_type': 'acceptance',
                            'priority_order': self.PRIORITY_MAPPING['acceptance'],
                            'priority_name': '验收款(溢出)',
                            'ratio': Decimal('0'),
                            'allocated_amount': amount,
                            'remaining_amount': _q(remaining_amount - amount)
                        })
                        remaining_amount = _q(remaining_amount - amount)
                        
                # 分配给质保金 (剩余全部给质保金，避免精度损失)
                if remaining_amount > 0:
                    writeoff_allocations.append({
                        'payment_type': 'warranty',
                        'priority_order': self.PRIORITY_MAPPING['warranty'],
                        'priority_name': '质保金(溢出)',
                        'ratio': Decimal('0'),
                        'allocated_amount': _q(remaining_amount),
                        'remaining_amount': Decimal('0')
                    })
                    remaining_amount = Decimal('0')
        
        return writeoff_allocations
    
    def create_priority_writeoffs(self, contract_amendment: ContractAmendment,
                                excess_amount: Decimal, operator: User,
                                remark: str = None) -> List[PrepaymentWriteOff]:
        """
        根据优先级创建核销记录
        
        Args:
            contract_amendment: 合同变更记录
            excess_amount: 超额金额
            operator: 操作人
            remark: 备注
            
        Returns:
            List[PrepaymentWriteOff]: 创建的核销记录列表
        """
        allocations = self.calculate_writeoff_priority(contract_amendment, excess_amount)
        # 通过合同编号查找销售合同
        contract = SalesContract.objects.filter(contract_no=contract_amendment.contract_no).first()
        if not contract:
            raise ValueError(f"未找到合同编号为 {contract_amendment.contract_no} 的销售合同，无法创建核销记录")
        created_writeoffs = []
        
        with transaction.atomic():
            for i, allocation in enumerate(allocations):
                if allocation['allocated_amount'] <= 0:
                    continue
                
                # 生成核销单号
                writeoff_no = self._generate_writeoff_no(
                    contract_amendment.contract_no,
                    allocation['payment_type'],
                    i + 1
                )
                
                # 创建核销记录
                writeoff = PrepaymentWriteOff.objects.create(
                    writeoff_no=writeoff_no,
                    writeoff_date=timezone.now().date(),
                    contract_amendment=contract_amendment,
                    contract=contract,
                    writeoff_type='excess_writeoff',
                    payment_type=allocation['payment_type'],
                    total_excess_amount=excess_amount,
                    writeoff_amount=allocation['allocated_amount'],
                    remaining_amount=allocation['remaining_amount'],
                    priority_order=allocation['priority_order'],
                    status='pending',
                    operator=operator,
                    remark=remark or f"合同变更超额核销-{allocation['priority_name']}"
                )
                
                created_writeoffs.append(writeoff)
        
        return created_writeoffs
    
    def execute_writeoff_by_priority(self, writeoff_id: int, operator: User) -> Dict:
        """
        按优先级执行核销
        
        Args:
            writeoff_id: 核销记录ID
            operator: 操作人
            
        Returns:
            Dict: 执行结果
        """
        try:
            with transaction.atomic():
                writeoff = PrepaymentWriteOff.objects.select_for_update().get(id=writeoff_id)
                
                if writeoff.status != 'pending':
                    return {
                        'success': False,
                        'message': f'核销记录状态为{writeoff.get_status_display()}，无法执行'
                    }
                
                # 检查是否有更高优先级的核销未完成
                higher_priority_pending = PrepaymentWriteOff.objects.filter(
                    contract_amendment=writeoff.contract_amendment,
                    priority_order__lt=writeoff.priority_order,
                    status__in=['pending', 'processing']
                ).exists()
                
                if higher_priority_pending:
                    return {
                        'success': False,
                        'message': '存在更高优先级的核销未完成，请先处理高优先级核销'
                    }
                
                # 执行核销
                writeoff.status = 'processing'
                writeoff.save()
                
                # 这里可以添加实际的核销业务逻辑
                # 例如：更新相关的收款记录、生成核销凭证等
                
                # 完成核销
                writeoff.status = 'completed'
                writeoff.save()
                
                return {
                    'success': True,
                    'message': f'核销执行成功 - {writeoff.get_payment_type_display()}',
                    'writeoff_id': writeoff.id,
                    'amount': writeoff.writeoff_amount
                }
                
        except PrepaymentWriteOff.DoesNotExist:
            return {
                'success': False,
                'message': '核销记录不存在'
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'核销执行失败：{str(e)}'
            }
    
    def get_writeoff_priority_status(self, contract_amendment: ContractAmendment) -> Dict:
        """
        获取合同变更的核销优先级状态
        
        Args:
            contract_amendment: 合同变更记录
            
        Returns:
            Dict: 核销优先级状态信息
        """
        writeoffs = PrepaymentWriteOff.objects.filter(
            contract_amendment=contract_amendment
        ).order_by('priority_order')
        
        priority_status = []
        total_amount = Decimal('0')
        completed_amount = Decimal('0')
        
        for writeoff in writeoffs:
            total_amount += writeoff.writeoff_amount
            if writeoff.status == 'completed':
                completed_amount += writeoff.writeoff_amount
                
            priority_status.append({
                'id': writeoff.id,
                'payment_type': writeoff.payment_type,
                'payment_type_display': writeoff.get_payment_type_display(),
                'priority_order': writeoff.priority_order,
                'priority_name': self.PRIORITY_NAMES.get(writeoff.priority_order, '未知'),
                'amount': writeoff.writeoff_amount,
                'status': writeoff.status,
                'status_display': writeoff.get_status_display(),
                'can_execute': self._can_execute_writeoff(writeoff, writeoffs)
            })
        
        return {
            'total_amount': total_amount,
            'completed_amount': completed_amount,
            'remaining_amount': total_amount - completed_amount,
            'completion_rate': float(completed_amount / total_amount * 100) if total_amount > 0 else 0,
            'priority_status': priority_status
        }
    
    def _get_payment_ratios(self, contract: SalesContract) -> Dict[str, Decimal]:
        """
        获取合同的付款比例配置
        
        Args:
            contract: 销售合同
            
        Returns:
            Dict[str, Decimal]: 付款比例配置
        """
        try:
            # 查找客户配置
            customer_config = None
            
            if contract:
                # 优先查找合同特定配置
                customer_config = CustomerPaymentRatio.objects.filter(
                    customer_name=contract.contract_name,
                    contract_no=contract.contract_no,
                    is_active=True
                ).first()
                
                # 如果没有合同特定配置，查找客户默认配置
                if not customer_config:
                    customer_config = CustomerPaymentRatio.objects.filter(
                        customer_name=contract.contract_name,
                        contract_no__isnull=True,
                        is_active=True,
                        is_default=True
                    ).first()
                
                # 如果没有客户默认配置，查找客户的任意配置
                if not customer_config:
                    customer_config = CustomerPaymentRatio.objects.filter(
                        customer_name=contract.contract_name,
                        is_active=True
                    ).first()
            
            # 如果找到客户配置，使用客户配置的比例
            if customer_config:
                return {
                    'material': Decimal(str(customer_config.material_ratio)),
                    'arrival': Decimal(str(customer_config.arrival_ratio)),
                    'acceptance': Decimal(str(customer_config.acceptance_ratio)),
                    'warranty': Decimal(str(customer_config.warranty_ratio)),
                }
            
            # 查找系统默认配置
            system_default = CustomerPaymentRatio.objects.filter(
                customer_name="系统默认",
                is_active=True,
                is_default=True
            ).first()
            
            if system_default:
                return {
                    'material': Decimal(str(system_default.material_ratio)),
                    'arrival': Decimal(str(system_default.arrival_ratio)),
                    'acceptance': Decimal(str(system_default.acceptance_ratio)),
                    'warranty': Decimal(str(system_default.warranty_ratio)),
                }
                
        except Exception as e:
            print(f"获取付款比例配置失败，使用默认比例: {str(e)}")
            
        # 默认比例
        return {
            'material': Decimal('20.00'),    # 备料款
            'arrival': Decimal('30.00'),     # 到货款
            'acceptance': Decimal('30.00'),  # 验收款
            'warranty': Decimal('10.00'),    # 质保金
        }
    
    def _generate_writeoff_no(self, contract_no: str, payment_type: str, sequence: int) -> str:
        """
        生成核销单号
        
        Args:
            contract_no: 合同编号
            payment_type: 付款类型
            sequence: 序号
            
        Returns:
            str: 核销单号
        """
        date_str = timezone.now().strftime('%Y%m%d')
        type_code = {
            'prepayment': 'YF',    # 预付款核销
            'material': 'BL',      # 备料款核销
            'arrival': 'DH',       # 到货款核销
            'acceptance': 'YS',    # 验收款核销
            'warranty': 'ZB'       # 质保金核销
        }.get(payment_type, 'HX')
        
        return f"{type_code}{date_str}{contract_no[-4:]}{sequence:02d}"
    
    def _can_execute_writeoff(self, current_writeoff: PrepaymentWriteOff, 
                            all_writeoffs: List[PrepaymentWriteOff]) -> bool:
        """
        判断是否可以执行核销
        
        Args:
            current_writeoff: 当前核销记录
            all_writeoffs: 所有核销记录
            
        Returns:
            bool: 是否可以执行
        """
        if current_writeoff.status != 'pending':
            return False
            
        # 检查是否有更高优先级的核销未完成
        for writeoff in all_writeoffs:
            if (writeoff.priority_order < current_writeoff.priority_order and 
                writeoff.status in ['pending', 'processing']):
                return False
                
        return True
