"""
双阶段核销服务
实现补充协议后的下一次发货时的双阶段核销逻辑：
1. 先核销10%预付款（正常核销）
2. 再核销超额部分
"""

from decimal import Decimal
from typing import Dict, List, Optional, Tuple
from django.db import transaction
from django.utils import timezone
from django.db.models import Sum, Q
from apps.finance_app.models import (
    PrepaymentWriteOff, ContractAmendment, SalesContract, SalesDelivery,
    WriteOffItem, CustomerPaymentRatio
)
from apps.users.models import User
from .writeoff_priority_service import WriteOffPriorityService


class TwoStageWriteOffService:
    """
    双阶段核销服务类
    
    功能：
    1. 检查合同是否有生效的补充协议且金额减少
    2. 检查是否是补充协议后的第一次发货
    3. 执行双阶段核销：
       - 阶段1：核销本次发货金额的10%预付款（正常核销）
       - 阶段2：核销超额预付款部分（超额核销）
    """
    
    def __init__(self):
        """初始化服务"""
        self.priority_service = WriteOffPriorityService()
    
    def check_and_process_writeoff_on_delivery(
        self, 
        delivery: SalesDelivery, 
        operator: User,
        force: bool = False
    ) -> Dict:
        """
        在发货时检查并处理双阶段核销
        
        Args:
            delivery: 发货记录
            operator: 操作人
            force: 是否强制执行（跳过第一次发货检查）
            
        Returns:
            Dict: 处理结果
        """
        try:
            # 1. 检查合同是否有生效的补充协议且金额减少
            amendment = self._get_effective_decrease_amendment(delivery.contract_no)
            if not amendment:
                return {
                    'success': True,
                    'message': '该合同无需要处理的补充协议',
                    'processed': False
                }
            
            # 2. 检查是否是补充协议后的第一次发货
            # 如果是强制执行，则跳过此检查
            if not force and not self._is_first_delivery_after_amendment(
                delivery.contract_no, 
                amendment, 
                current_delivery_id=delivery.id
            ):
                return {
                    'success': True,
                    'message': '不是补充协议后的第一次发货，跳过双阶段核销',
                    'processed': False
                }
            
            # 3. 执行双阶段核销
            result = self._execute_two_stage_writeoff(
                delivery=delivery,
                amendment=amendment,
                operator=operator
            )
            
            # 4. 标记补充协议已处理第一次发货核销
            amendment.writeoff_processed = True
            amendment.writeoff_date = timezone.now().date()
            amendment.writeoff_notes = f'第一次发货批次核销已处理，批次号：{delivery.batch_no}'
            amendment.save()
            
            return result
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'message': f'双阶段核销处理失败：{str(e)}',
                'processed': False
            }
    
    def _get_effective_decrease_amendment(
        self, 
        contract_no: str
    ) -> Optional[ContractAmendment]:
        """
        获取合同的有效且金额减少的补充协议
        
        Args:
            contract_no: 合同编号
            
        Returns:
            Optional[ContractAmendment]: 补充协议记录，如果没有则返回None
        """
        # 查找生效的、金额减少的补充协议
        amendment = ContractAmendment.objects.filter(
            contract_no=contract_no,
            status='effective',
            amendment_type='amount_decrease',
            amount_difference__lt=0  # 金额减少
        ).order_by('-effective_date', '-created_at').first()
        
        return amendment
    
    def _is_first_delivery_after_amendment(
        self, 
        contract_no: str, 
        amendment: ContractAmendment,
        current_delivery_id: Optional[int] = None
    ) -> bool:
        """
        检查是否是补充协议后的第一次发货
        
        Args:
            contract_no: 合同编号
            amendment: 补充协议记录
            current_delivery_id: 当前发货记录ID（用于排除）
            
        Returns:
            bool: 是否是第一次发货
        """
        # 如果补充协议已经标记为已处理，说明不是第一次
        if amendment.writeoff_processed:
            return False
        
        # 检查该合同在补充协议生效后是否有其他发货记录
        # 使用effective_date或amendment_date作为判断基准
        check_date = amendment.effective_date or amendment.amendment_date
        
        query = SalesDelivery.objects.filter(
            contract_no=contract_no,
            delivery_date__gte=check_date
        )
        
        # 排除当前发货记录（如果已创建）
        if current_delivery_id:
            query = query.exclude(id=current_delivery_id)
        
        existing_deliveries = query.exists()
        
        # 如果没有其他发货记录，说明是第一次
        return not existing_deliveries
    
    def _execute_two_stage_writeoff(
        self,
        delivery: SalesDelivery,
        amendment: ContractAmendment,
        operator: User
    ) -> Dict:
        """
        执行双阶段核销
        
        Args:
            delivery: 发货记录
            amendment: 补充协议记录
            operator: 操作人
            
        Returns:
            Dict: 处理结果
        """
        with transaction.atomic():
            results = []
            
            # 获取预付款比例
            prepayment_ratio = self._get_prepayment_ratio(amendment)
            
            # 阶段1：核销本次发货金额的10%预付款（正常核销）
            stage1_result = self._stage1_normal_writeoff(
                delivery=delivery,
                amendment=amendment,
                prepayment_ratio=prepayment_ratio,
                operator=operator
            )
            results.append(stage1_result)
            
            # 阶段2：核销超额预付款部分（超额核销）
            stage2_result = self._stage2_excess_writeoff(
                delivery=delivery,
                amendment=amendment,
                prepayment_ratio=prepayment_ratio,
                operator=operator
            )
            results.append(stage2_result)
            
            return {
                'success': True,
                'message': '双阶段核销执行成功',
                'processed': True,
                'stage1': stage1_result,
                'stage2': stage2_result,
                'delivery_id': delivery.id,
                'batch_no': delivery.batch_no
            }
    
    def _stage1_normal_writeoff(
        self,
        delivery: SalesDelivery,
        amendment: ContractAmendment,
        prepayment_ratio: Decimal,
        operator: User
    ) -> Dict:
        """
        阶段1：核销本次发货金额的10%预付款（正常核销）
        
        Args:
            delivery: 发货记录
            amendment: 补充协议记录
            prepayment_ratio: 预付款比例
            operator: 操作人
            
        Returns:
            Dict: 阶段1处理结果
        """
        # 计算本次发货的预付款核销金额
        delivery_amount = Decimal(str(delivery.amount))
        normal_writeoff_amount = delivery_amount * prepayment_ratio
        
        # 创建正常核销记录
        writeoff = PrepaymentWriteOff.objects.create(
            writeoff_date=timezone.now().date(),
            contract_amendment=amendment,
            contract=delivery.contract_no,
            writeoff_type='normal_writeoff',
            payment_type='prepayment',
            writeoff_amount=normal_writeoff_amount,
            remaining_amount=Decimal('0'),
            priority_order=self.priority_service.get_priority_order('prepayment'),
            status='completed',
            operator=operator,
            batch_no=delivery.batch_no,
            delivery=delivery,
            remark=f'阶段1：正常核销，发货批次{delivery.batch_no}的{prepayment_ratio * 100}%预付款'
        )
        
        return {
            'success': True,
            'stage': 'stage1_normal',
            'writeoff_id': writeoff.id,
            'writeoff_no': writeoff.writeoff_no,
            'amount': float(normal_writeoff_amount),
            'message': f'阶段1：正常核销{normal_writeoff_amount}元预付款'
        }
    
    def _stage2_excess_writeoff(
        self,
        delivery: SalesDelivery,
        amendment: ContractAmendment,
        prepayment_ratio: Decimal,
        operator: User
    ) -> Dict:
        """
        阶段2：核销超额预付款部分（超额核销）
        
        Args:
            delivery: 发货记录
            amendment: 补充协议记录
            prepayment_ratio: 预付款比例
            operator: 操作人
            
        Returns:
            Dict: 阶段2处理结果
        """
        # 计算超额预付款金额
        amount_difference = abs(amendment.amount_difference)
        excess_prepayment_amount = amount_difference * prepayment_ratio
        
        # 获取本次发货的货款金额（批次金额）
        delivery_amount = Decimal(str(delivery.amount))
        
        # 使用优先级服务计算核销分配
        allocations = self.priority_service.calculate_writeoff_priority_with_material(
            contract_amendment=amendment,
            excess_amount=excess_prepayment_amount,
            material_amount=delivery_amount
        )
        
        # 创建超额核销记录
        created_writeoffs = []
        for allocation in allocations:
            if allocation['allocated_amount'] <= 0:
                continue
            
            writeoff = PrepaymentWriteOff.objects.create(
                writeoff_date=timezone.now().date(),
                contract_amendment=amendment,
                contract=delivery.contract_no,
                writeoff_type='excess_writeoff',
                payment_type=allocation['payment_type'],
                total_excess_amount=excess_prepayment_amount,
                writeoff_amount=allocation['allocated_amount'],
                remaining_amount=allocation['remaining_amount'],
                priority_order=allocation['priority_order'],
                status='completed',
                operator=operator,
                batch_no=delivery.batch_no,
                delivery=delivery,
                remark=f'阶段2：超额核销-{allocation["priority_name"]}，发货批次{delivery.batch_no}'
            )
            created_writeoffs.append({
                'writeoff_id': writeoff.id,
                'writeoff_no': writeoff.writeoff_no,
                'payment_type': allocation['payment_type'],
                'amount': float(allocation['allocated_amount'])
            })
        
        return {
            'success': True,
            'stage': 'stage2_excess',
            'total_excess_amount': float(excess_prepayment_amount),
            'writeoffs': created_writeoffs,
            'message': f'阶段2：超额核销{excess_prepayment_amount}元，已分配到{len(created_writeoffs)}个核销记录'
        }
    
    def _get_prepayment_ratio(self, amendment: ContractAmendment) -> Decimal:
        """
        获取预付款比例
        
        Args:
            amendment: 补充协议记录
            
        Returns:
            Decimal: 预付款比例
        """
        try:
            # 优先使用补充协议中的预付款比例
            if amendment.amended_prepayment_ratio:
                return Decimal(str(amendment.amended_prepayment_ratio)) / Decimal('100')
            
            # 查找客户配置
            customer_config = None
            
            # 优先查找合同特定配置
            customer_config = CustomerPaymentRatio.objects.filter(
                customer_name=amendment.contract_name,
                contract_no=amendment.contract_no,
                is_active=True
            ).first()
            
            # 如果没有合同特定配置，查找客户默认配置
            if not customer_config:
                customer_config = CustomerPaymentRatio.objects.filter(
                    customer_name=amendment.contract_name,
                    contract_no__isnull=True,
                    is_active=True,
                    is_default=True
                ).first()
            
            # 如果没有客户默认配置，查找客户的任意配置
            if not customer_config:
                customer_config = CustomerPaymentRatio.objects.filter(
                    customer_name=amendment.contract_name,
                    is_active=True
                ).first()
            
            # 如果找到客户配置，使用客户配置的预付款比例
            if customer_config:
                return Decimal(str(customer_config.prepayment_ratio)) / Decimal('100')
            
            # 查找系统默认配置
            system_default = CustomerPaymentRatio.objects.filter(
                customer_name="系统默认",
                is_active=True,
                is_default=True
            ).first()
            
            if system_default:
                return Decimal(str(system_default.prepayment_ratio)) / Decimal('100')
            
            # 默认返回10%
            return Decimal('0.10')
            
        except Exception as e:
            print(f"获取预付款比例配置失败，使用默认比例10%: {str(e)}")
            return Decimal('0.10')

