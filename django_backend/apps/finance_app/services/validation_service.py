"""
数据校验和业务规则控制服务
提供合同变更、预付款核销、补充付款的数据校验和业务规则控制
"""

from decimal import Decimal
from django.core.exceptions import ValidationError
from django.db.models import Sum, Q
from django.db import connections
from django.utils import timezone
from datetime import datetime, timedelta
from ..models import (
    SalesContract, ContractAmendment, PrepaymentWriteOff, 
    SupplementaryPayment, Payment, WriteOffItem, WriteOff, Customer,
    ContractSettlement
)


class ValidationService:
    """数据校验和业务规则控制服务"""
    
    def validate_contract_amendment(self, amendment_data):
        """
        验证合同变更数据
        
        Args:
            amendment_data: 合同变更数据字典
            
        Returns:
            dict: 验证结果
            
        Raises:
            ValidationError: 验证失败时抛出异常
        """
        errors = []
        warnings = []
        
        # 基础数据验证
        contract_no = amendment_data.get('contract_no')
        if not contract_no:
            errors.append("合同编号不能为空")
            return {'valid': False, 'errors': errors, 'warnings': warnings}
        
        # 合同名称验证
        contract_name = amendment_data.get('contract_name', '').strip()
        if not contract_name:
            errors.append("合同名称不能为空")
        
        # 注意：合同变更数据来自OA系统，不需要验证SalesContract表中的记录
        # 因此移除了对SalesContract.objects.get()的调用和合同状态验证
        
        # 变更金额验证
        amount_difference = amendment_data.get('amount_difference', 0)
        if amount_difference == 0:
            warnings.append("变更金额为0，请确认是否需要进行此变更")
        
        # 变更原因验证
        change_reason = amendment_data.get('change_reason', '').strip()
        if not change_reason:
            errors.append("变更原因不能为空")
        elif len(change_reason) < 10:
            warnings.append("变更原因过于简单，建议详细说明")
        
        # 变更日期验证
        amendment_date = amendment_data.get('amendment_date')
        if amendment_date:
            if isinstance(amendment_date, str):
                try:
                    amendment_date = datetime.strptime(amendment_date, '%Y-%m-%d').date()
                except ValueError:
                    errors.append("变更日期格式不正确")
                    return {'valid': False, 'errors': errors, 'warnings': warnings}
            
            if amendment_date > timezone.now().date():
                warnings.append("变更日期为未来日期，请确认")
        
        # 检查是否存在未完成的变更（基于合同编号）
        pending_amendments = ContractAmendment.objects.filter(
            contract_no=contract_no,
            status__in=['pending', 'approved']
        ).count()
        
        if pending_amendments > 0:
            warnings.append(f"该合同存在{pending_amendments}个未完成的变更，请注意处理顺序")
        
        # 变更金额合理性检查
        if amount_difference != 0:
            original_amount = amendment_data.get('original_amount', 0)
            if original_amount and original_amount > 0:
                change_percentage = abs(Decimal(str(amount_difference))) / Decimal(str(original_amount)) * 100
                
                if change_percentage > 50:
                    warnings.append(f"变更金额占原合同金额的{change_percentage:.1f}%，变更幅度较大")
                elif change_percentage > 20:
                    warnings.append(f"变更金额占原合同金额的{change_percentage:.1f}%，请确认变更合理性")
        
        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings
        }
    
    def validate_prepayment_writeoff(self, writeoff_data):
        """
        验证预付款核销数据
        
        Args:
            writeoff_data: 预付款核销数据字典
            
        Returns:
            dict: 验证结果
        """
        errors = []
        warnings = []
        
        # 基础数据验证
        # contract 字段是合同编号（字符串），从 uf_xshtxxjmbx 表中查找
        contract_no = writeoff_data.get('contract')
        if not contract_no:
            errors.append("合同不能为空")
            return {'valid': False, 'errors': errors, 'warnings': warnings}
        
        # 从 uf_xshtxxjmbx 表中查找合同
        contract = None
        try:
            # 使用原生SQL查询 uf_xshtxxjmbx 表（SQL Server语法）
            sql = """
                SELECT TOP 1
                    c.id,
                    c.htmc,
                    c.htbh,
                    c.htjehs,
                    c.htzt,
                    k.khqc as customer_name
                FROM
                    uf_xshtxxjmbx AS c
                JOIN uf_khxxxz AS k ON c.khqc = k.id
                WHERE c.htbh = %s;
            """
            
            with connections['sqlserver_oa_ecology9'].cursor() as cursor:
                cursor.execute(sql, (contract_no,))
                columns = [col[0] for col in cursor.description]
                rows = cursor.fetchall()
                
                if rows:
                    contract = dict(zip(columns, rows[0]))
        except Exception as e:
            errors.append(f"查找合同时出错: {str(e)}")
            return {'valid': False, 'errors': errors, 'warnings': warnings}
        
        if not contract:
            errors.append("指定的合同不存在")
            return {'valid': False, 'errors': errors, 'warnings': warnings}
        
        # 优先检查合同是否已进行终止结算（检查合同终止结算表）
        try:
            completed_settlement = ContractSettlement.objects.filter(
                contract=contract_no,
                status='completed'  # 只检查已完成的终止结算
            ).first()
            
            if completed_settlement:
                errors.append(f"合同 {contract_no} 已完成终止结算，禁止进行核销操作")
                return {'valid': False, 'errors': errors, 'warnings': warnings}
        except Exception as e:
            # 如果查询失败，记录日志但不阻止核销（避免影响正常流程）
            print(f'检查合同终止结算记录失败: {str(e)}')
        
        # 合同状态验证 (htzt: 0=执行中, 1=终止, 2=完成)
        # 只有执行中的合同可以核销
        # 注意：htzt 是从数据库查询返回的，SQL Server 返回的是整数类型（0, 1, 2）
        htzt = contract.get('htzt')
        # 兼容整数和字符串两种类型：0 或 '0' 都表示执行中
        if htzt not in [0, '0']:
            errors.append("只能对执行中的合同进行核销")
        
        # 核销金额验证
        input_writeoff_amount = Decimal(str(writeoff_data.get('writeoff_amount', 0)))
        if input_writeoff_amount <= 0:
            errors.append("核销金额必须大于0")
        
        # 核销类型验证
        writeoff_type = writeoff_data.get('writeoff_type')
        if writeoff_type not in ['excess_writeoff', 'normal_writeoff']:
            errors.append("核销类型无效，必须是 'excess_writeoff' 或 'normal_writeoff'")
        
        # 检查可用余额
        # 核销的余额检查逻辑（修正版）：
        # 1. 优先通过合同中的客户名称查找客户
        # 2. 根据核销的款项类型（payment_type）查找该客户对应的Payment记录
        #    - payment_type='material'（货款）-> 查询Payment中type='material'或'arrival'的记录
        #    - payment_type='acceptance'（验收款）-> 查询Payment中type='acceptance'的记录
        #    - payment_type='warranty'（质保金）-> 查询Payment中type='warranty'的记录
        #    - 如果没有指定payment_type，则查询所有类型的Payment记录
        # 3. 查找这些Payment记录关联的WriteOffItem中已核销的金额
        # 4. 可用余额 = Payment的已到款金额 - WriteOffItem中已核销金额
        
        # 获取核销的款项类型
        payment_type = writeoff_data.get('payment_type')
        
        # 优先通过合同查询中的客户名称来查找客户
        customer = None
        if contract.get('customer_name'):
            customer_name_from_contract = contract.get('customer_name')
            print(f"[验证调试] 合同中的客户名称: '{customer_name_from_contract}'")
            try:
                # 先尝试精确匹配
                customer = Customer.objects.filter(name=customer_name_from_contract).first()
                if customer:
                    print(f"[验证调试] 通过客户名称精确匹配找到客户: ID={customer.id}, 名称='{customer.name}'")
                else:
                    # 尝试模糊匹配（去除空格）
                    customer = Customer.objects.filter(name__iexact=customer_name_from_contract.strip()).first()
                    if customer:
                        print(f"[验证调试] 通过客户名称模糊匹配找到客户: ID={customer.id}, 名称='{customer.name}'")
                    else:
                        # 列出所有客户供参考
                        all_customers = Customer.objects.all()[:5]
                        print(f"[验证调试] 未找到匹配的客户，前5个客户列表: {[c.name for c in all_customers]}")
            except Exception as e:
                print(f"[验证调试] 查找客户时出错: {str(e)}")
        
        # 如果通过客户名称没找到，尝试通过合同的Payment记录查找客户
        if not customer:
            # 查找该合同的任意Payment记录以获取客户
            any_payment = Payment.objects.filter(
                contract__contract_no=contract_no
            ).exclude(customer__isnull=True).first()
            if any_payment:
                customer = any_payment.customer
                print(f"[验证调试] 通过合同Payment记录找到客户: {customer.name if customer else 'None'}")
        
        # 如果仍然没有找到，尝试通过合同的任意Payment记录查找客户
        if not customer:
            contract_payments = Payment.objects.filter(
                contract__contract_no=contract_no
            ).exclude(customer__isnull=True).exclude(status='cancelled')
            for payment in contract_payments:
                if payment.customer:
                    customer = payment.customer
                    print(f"[验证调试] 通过合同Payment记录找到客户: {customer.name if customer else 'None'}")
                    break
        
        if not customer:
            errors.append("无法找到关联的客户信息，无法验证可用余额")
            return {'valid': False, 'errors': errors, 'warnings': warnings}
        
        # 根据payment_type确定要查询的Payment类型
        # payment_type映射关系：
        # - 'prepayment'（预付款）-> Payment中type='prepayment'
        # - 'material'（备料款）-> Payment中type='material'
        # - 'arrival'（到货款）-> Payment中type='arrival'
        # - 'acceptance'（验收款）-> Payment中type='acceptance'
        # - 'warranty'（质保金）-> Payment中type='warranty'
        # - 如果没有指定payment_type，查询所有类型的Payment记录
        payment_type_filter = None
        if payment_type == 'prepayment':
            payment_type_filter = Q(type='prepayment')
        elif payment_type == 'material':
            payment_type_filter = Q(type='material')
        elif payment_type == 'arrival':
            payment_type_filter = Q(type='arrival')
        elif payment_type == 'acceptance':
            payment_type_filter = Q(type='acceptance')
        elif payment_type == 'warranty':
            payment_type_filter = Q(type='warranty')
        else:
            # 如果没有指定payment_type，查询所有类型的Payment记录
            payment_type_filter = Q()  # 不限制类型
        
        # 查找该客户对应的Payment记录（通过客户关联）
        # 先查询所有状态的记录，用于调试
        all_customer_payments = Payment.objects.filter(
            customer=customer
        )
        if payment_type_filter is not None:
            all_customer_payments = all_customer_payments.filter(payment_type_filter)
        
        print(f"[验证调试] 客户ID: {customer.id}, 客户名称: {customer.name}")
        print(f"[验证调试] 核销款项类型: {payment_type}")
        print(f"[验证调试] 该客户对应类型的Payment记录数（不限状态）: {all_customer_payments.count()}")
        if all_customer_payments.exists():
            for p in all_customer_payments:
                print(f"[验证调试]   - Payment ID: {p.id}, 类型: {p.type}, 金额: {p.amount}, 状态: {p.status}, 合同: {p.contract.contract_no if p.contract else None}")
        
        # 查询有效状态的Payment记录（用于计算可用余额）
        # 注意：排除'cancelled'状态，但包含其他所有状态
        customer_payments = Payment.objects.filter(
            customer=customer
        ).exclude(status='cancelled')
        if payment_type_filter is not None:
            customer_payments = customer_payments.filter(payment_type_filter)
        
        # 计算该客户对应类型Payment的总金额
        total_payments = customer_payments.aggregate(total=Sum('amount'))['total'] or Decimal('0')
        
        # 获取这些Payment记录的ID列表
        payment_ids = list(customer_payments.values_list('id', flat=True))
        
        # 调试信息：记录查询结果
        print(f"[验证调试] 合同编号: {contract_no}, 客户: {customer.name if customer else 'None'}")
        print(f"[验证调试] 客户对应类型Payment记录数（排除cancelled）: {customer_payments.count()}, Payment IDs: {payment_ids}")
        print(f"[验证调试] 总到款金额: {total_payments}")
        
        # 如果payment_ids为空，说明该客户没有对应类型的Payment记录
        if not payment_ids:
            total_writeoffs = Decimal('0')
            payment_type_desc = {
                'prepayment': '预付款（prepayment）',
                'material': '备料款（material）',
                'arrival': '到货款（arrival）',
                'acceptance': '验收款（acceptance）',
                'warranty': '质保金（warranty）'
            }.get(payment_type, '对应类型')
            print(f"[验证调试] 警告: 该客户没有{payment_type_desc}类型的Payment记录")
            
            # 检查该客户是否有其他类型的付款记录
            all_customer_payments_check = Payment.objects.filter(customer=customer).exclude(status='cancelled')
            payment_types = all_customer_payments_check.values_list('type', flat=True).distinct()
            print(f"[验证调试] 该客户所有类型的付款记录: {list(payment_types)}")
            
            # 如果没有对应类型的Payment记录，可用余额为0，给出明确提示
            available_balance = Decimal('0')
            if input_writeoff_amount > 0:
                if writeoff_type == 'excess_writeoff':
                    warnings.append(f"该客户没有{payment_type_desc}类型的到款记录，可用余额为0，本次为超额核销，允许执行")
                else:
                    error_msg = f"该客户没有{payment_type_desc}类型的到款记录，无法进行正常核销。"
                    if payment_types:
                        error_msg += f"该客户有{', '.join(payment_types)}类型的付款记录。"
                    error_msg += "如需核销，请选择'超额核销'类型，或确认该合同是否有对应类型的到款记录。"
                    errors.append(error_msg)
            return {
                'valid': len(errors) == 0,
                'errors': errors,
                'warnings': warnings,
                'available_balance': float(available_balance)
            }
        else:
            # 计算已核销金额 - 正确处理核销和反核销记录（与views.py中的writeoff_status方法保持一致）
            # 1. 获取所有已确认的核销明细（包括正向核销和反核销）
            confirmed_items = WriteOffItem.objects.filter(
                payment_id__in=payment_ids,
                writeoff__status='confirmed'
            )
            
            # 2. 分别计算正向核销和反核销的金额（排除应收账款记录）
            forward_writeoff_amount = confirmed_items.filter(
                writeoff__type='writeoff',
                is_receivable=False  # 排除应收账款记录
            ).aggregate(total=Sum('amount', default=0))['total'] or Decimal('0')
            
            reverse_amount = confirmed_items.filter(
                writeoff__type='reverse',
                is_receivable=False  # 排除应收账款记录
            ).aggregate(total=Sum('amount', default=0))['total'] or Decimal('0')
            
            # 3. 净核销金额 = 正向核销金额 - 反核销金额
            total_writeoffs = forward_writeoff_amount - reverse_amount
            
            # 确保已核销金额不为负数
            total_writeoffs = max(Decimal('0'), total_writeoffs)
            
            print(f"[验证调试] 正向核销金额: {forward_writeoff_amount}, 反核销金额: {reverse_amount}, 净核销金额: {total_writeoffs}")
        
        # 计算可用余额 = Payment的已到款金额 - WriteOffItem中已核销金额
        available_balance = Decimal(str(total_payments)) - Decimal(str(total_writeoffs))
        print(f"[验证调试] 可用余额: {available_balance} = {total_payments} - {total_writeoffs}")
        
        # 如果可用余额为0或负数，且核销金额大于0，给出警告但不阻止（因为可能是超额核销）
        if available_balance <= 0 and input_writeoff_amount > 0:
            if writeoff_type == 'excess_writeoff':
                # 超额核销允许超过可用余额
                warnings.append(f"当前可用余额为{available_balance}，本次为超额核销，允许执行")
            else:
                # 正常核销不允许超过可用余额
                errors.append(f"核销金额({input_writeoff_amount})超过可用余额({available_balance})，当前预付款余额不足")
        elif input_writeoff_amount > available_balance:
            errors.append(f"核销金额({input_writeoff_amount})超过可用余额({available_balance})")
        elif available_balance > 0 and input_writeoff_amount > available_balance * Decimal('0.8'):
            percentage = input_writeoff_amount / available_balance * Decimal('100')
            warnings.append(f"核销金额较大，将使用{percentage:.1f}%的可用余额")
        
        # 核销日期验证
        writeoff_date = writeoff_data.get('writeoff_date')
        if writeoff_date:
            if isinstance(writeoff_date, str):
                try:
                    writeoff_date = datetime.strptime(writeoff_date, '%Y-%m-%d').date()
                except ValueError:
                    errors.append("核销日期格式不正确")
                    return {'valid': False, 'errors': errors, 'warnings': warnings}
            
            # 从 uf_xshtxxjmbx 表中获取合同签订日期（如果有 qyrq 字段）
            # 这里暂时跳过日期验证，因为需要知道外部表的具体字段结构
            # if writeoff_date > timezone.now().date():
            #     warnings.append("核销日期为未来日期，请确认")
        
        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings,
            'available_balance': float(available_balance)
        }
    
    def validate_supplementary_payment(self, payment_data):
        """
        验证补充付款数据
        
        Args:
            payment_data: 补充付款数据字典
            
        Returns:
            dict: 验证结果
        """
        errors = []
        warnings = []
        
        # 基础数据验证
        contract_id = payment_data.get('contract')
        if not contract_id:
            errors.append("合同ID不能为空")
            return {'valid': False, 'errors': errors, 'warnings': warnings}
        
        try:
            contract = SalesContract.objects.get(id=contract_id)
        except SalesContract.DoesNotExist:
            errors.append("指定的合同不存在")
            return {'valid': False, 'errors': errors, 'warnings': warnings}
        
        # 合同状态验证
        if contract.status not in ['0', '1', '2']:  # 0:执行中, 1:已终止, 2:已完成
            errors.append("只能对有效、执行中或已完成的合同进行补充付款")
        
        # 付款金额验证
        amount = payment_data.get('amount', 0)
        if amount <= 0:
            errors.append("付款金额必须大于0")
        
        # 付款方式验证
        payment_method = payment_data.get('payment_method')
        if payment_method not in ['bank_transfer', 'cash', 'check', 'other']:
            errors.append("付款方式无效")
        
        # 付款日期验证
        payment_date = payment_data.get('payment_date')
        if payment_date:
            if isinstance(payment_date, str):
                try:
                    payment_date = datetime.strptime(payment_date, '%Y-%m-%d').date()
                except ValueError:
                    errors.append("付款日期格式不正确")
                    return {'valid': False, 'errors': errors, 'warnings': warnings}
            
            if payment_date < contract.sign_date:
                errors.append("付款日期不能早于合同签订日期")
            
            if payment_date > timezone.now().date():
                warnings.append("付款日期为未来日期，请确认")
        
        # 检查合同总金额
        contract_amount = contract.total_amount or Decimal('0')
        existing_payments = Payment.objects.filter(
            contract=contract,
            status='confirmed'
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0')
        
        existing_supplements = SupplementaryPayment.objects.filter(
            contract=contract,
            status__in=['pending', 'completed']
        ).aggregate(total=Sum('required_amount'))['total'] or Decimal('0')
        
        total_paid = existing_payments + existing_supplements + Decimal(str(amount))
        
        if total_paid > contract_amount * Decimal('1.2'):  # 允许超出合同金额20%
            warnings.append(f"总付款金额({total_paid})超出合同金额({contract_amount})较多，请确认")
        elif total_paid > contract_amount:
            warnings.append(f"总付款金额({total_paid})超出合同金额({contract_amount})")
        
        # 付款原因验证
        reason = payment_data.get('reason', '').strip()
        if not reason:
            warnings.append("建议填写补充付款原因")
        
        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings,
            'contract_amount': float(contract_amount),
            'existing_payments': float(existing_payments),
            'existing_supplements': float(existing_supplements),
            'total_after_payment': float(total_paid)
        }
    
    def query_payment_balance(self, contract_no, customer_name):
        """
        查询合同和客户的到款金额和可用余额
        
        Args:
            contract_no: 合同编号
            customer_name: 客户名称
            
        Returns:
            dict: 查询结果，包含到款金额和可用余额信息
        """
        result = {
            'contract_no': contract_no,
            'customer_name': customer_name,
            'customer_id': None,
            'payments': [],
            'total_amount': Decimal('0'),
            'total_writeoff_amount': Decimal('0'),
            'available_balance': Decimal('0'),
            'errors': []
        }
        
        try:
            # 1. 查找客户
            try:
                customer = Customer.objects.get(name=customer_name)
                result['customer_id'] = customer.id
            except Customer.DoesNotExist:
                result['errors'].append(f"客户 '{customer_name}' 不存在")
                return result
            except Customer.MultipleObjectsReturned:
                # 如果存在多个同名客户，取第一个
                customer = Customer.objects.filter(name=customer_name).first()
                result['customer_id'] = customer.id if customer else None
                if not customer:
                    result['errors'].append(f"客户 '{customer_name}' 查询异常")
                    return result
            
            # 2. 通过Customer的id在Payment表中查找该客户的到款记录
            payments = Payment.objects.filter(
                customer_id=customer.id
            ).select_related('contract', 'customer')
            
            # 如果提供了合同编号，可以进一步过滤（但不强制要求）
            if contract_no:
                # 先尝试查找关联该合同的记录
                contract_payments = payments.filter(contract__contract_no=contract_no)
                if contract_payments.exists():
                    payments = contract_payments
                # 如果没有找到关联该合同的记录，仍然显示该客户的所有到款记录
                # 这样可以看到该客户的所有到款情况
            
            # 3. 计算总到款金额
            total_amount = payments.aggregate(total=Sum('amount'))['total'] or Decimal('0')
            result['total_amount'] = total_amount
            
            # 4. 获取所有Payment的ID列表
            payment_ids = list(payments.values_list('id', flat=True))
            
            # 5. 通过Payment的id在WriteOffItem表中统计已核销金额
            if payment_ids:
                # 计算已核销金额 - 正确处理核销和反核销记录（与views.py中的writeoff_status方法保持一致）
                # 1. 获取所有已确认的核销明细（包括正向核销和反核销）
                confirmed_items = WriteOffItem.objects.filter(
                    payment_id__in=payment_ids,
                    writeoff__status='confirmed'
                )
                
                # 2. 分别计算正向核销和反核销的金额（排除应收账款记录）
                writeoff_amount = confirmed_items.filter(
                    writeoff__type='writeoff',
                    is_receivable=False  # 排除应收账款记录
                ).aggregate(total=Sum('amount', default=0))['total'] or Decimal('0')
                
                reverse_amount = confirmed_items.filter(
                    writeoff__type='reverse',
                    is_receivable=False  # 排除应收账款记录
                ).aggregate(total=Sum('amount', default=0))['total'] or Decimal('0')
                
                # 3. 净核销金额 = 正向核销金额 - 反核销金额
                total_writeoff_amount = writeoff_amount - reverse_amount
                
                # 确保已核销金额不为负数
                total_writeoff_amount = max(Decimal('0'), total_writeoff_amount)
                
                result['total_writeoff_amount'] = total_writeoff_amount
                
                # 6. 计算可用余额 = 总到款金额 - 已核销金额
                result['available_balance'] = total_amount - total_writeoff_amount
                
                # 7. 详细列出每个Payment的信息
                for payment in payments:
                    # 计算每个Payment的已核销金额（使用相同的逻辑）
                    payment_confirmed_items = WriteOffItem.objects.filter(
                        payment_id=payment.id,
                        writeoff__status='confirmed'
                    )
                    
                    payment_writeoff_amount = payment_confirmed_items.filter(
                        writeoff__type='writeoff',
                        is_receivable=False
                    ).aggregate(total=Sum('amount', default=0))['total'] or Decimal('0')
                    
                    payment_reverse_amount = payment_confirmed_items.filter(
                        writeoff__type='reverse',
                        is_receivable=False
                    ).aggregate(total=Sum('amount', default=0))['total'] or Decimal('0')
                    
                    # 净核销金额
                    payment_net_writeoff = max(Decimal('0'), payment_writeoff_amount - payment_reverse_amount)
                    
                    payment_available_balance = payment.amount - payment_net_writeoff
                    
                    result['payments'].append({
                        'payment_id': payment.id,
                        'amount': float(payment.amount),
                        'writeoff_amount': float(payment_net_writeoff),
                        'available_balance': float(payment_available_balance),
                        'payment_date': payment.payment_date.strftime('%Y-%m-%d') if payment.payment_date else None,
                        'type': payment.type,
                        'status': payment.status,
                        'contract_no': payment.contract.contract_no if payment.contract else None
                    })
            else:
                result['errors'].append("该客户没有找到相关的到款记录")
            
        except Exception as e:
            result['errors'].append(f"查询过程中出错: {str(e)}")
        
        return result
    
    def validate_business_rules(self, operation_type, data):
        """
        验证业务规则
        
        Args:
            operation_type: 操作类型 ('amendment', 'writeoff', 'supplement')
            data: 数据字典
            
        Returns:
            dict: 验证结果
        """
        if operation_type == 'amendment':
            return self.validate_contract_amendment(data)
        elif operation_type == 'writeoff':
            return self.validate_prepayment_writeoff(data)
        elif operation_type == 'supplement':
            return self.validate_supplementary_payment(data)
        else:
            return {
                'valid': False,
                'errors': ['无效的操作类型'],
                'warnings': []
            }