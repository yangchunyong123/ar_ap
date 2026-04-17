from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from decimal import Decimal
from apps.finance_app.models import SalesContract, Payment, WriteOff, WriteOffItem, ContractSettlement
import datetime
import uuid


class Command(BaseCommand):
    """
    合同终止结算命令
    用于处理合同终止时的预付款一次性结算
    比较合同下的应收和预收，多退少补
    """
    help = '合同终止结算处理'

    def add_arguments(self, parser):
        # 添加合同编号参数
        parser.add_argument('contract_no', type=str, help='合同编号')
        parser.add_argument('--operator', type=str, help='操作人姓名', default='系统管理员')
        parser.add_argument('--force', action='store_true', help='强制执行，即使合同状态不是终止')

    def handle(self, *args, **options):
        contract_no = options['contract_no']
        operator = options['operator']
        force = options['force']
        
        try:
            # 获取合同信息
            try:
                contract = SalesContract.objects.get(contract_no=contract_no)
            except SalesContract.DoesNotExist:
                self.stdout.write(self.style.ERROR(f'合同 {contract_no} 不存在！'))
                return
            
            # 检查合同状态
            if contract.status != '1' and not force:  # '1'表示终止状态
                self.stdout.write(self.style.ERROR(f'合同 {contract_no} 不是终止状态！使用 --force 参数强制执行。'))
                return
            
            # 执行结算处理
            result = self.process_settlement(contract, operator)
            
            if result['success']:
                self.stdout.write(self.style.SUCCESS(f'合同 {contract_no} 结算成功！'))
                self.stdout.write(f'结算单号: {result["settlement_no"]}')
                self.stdout.write(f'结算类型: {result["settlement_type"]}')
                self.stdout.write(f'结算金额: {result["settlement_amount"]}')
            else:
                self.stdout.write(self.style.ERROR(f'合同 {contract_no} 结算失败: {result["message"]}'))
                
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'处理失败: {str(e)}'))
    
    @transaction.atomic
    def process_settlement(self, contract, operator):
        """
        处理合同终止结算
        比较合同下的应收和预收，多退少补
        """
        # 计算已收预付款总额
        total_prepaid = Payment.objects.filter(
            contract=contract,
            type='prepayment'
        ).aggregate(total=models.Sum('amount'))['total'] or Decimal('0.00')
        
        # 计算应收总额（合同总额的10%作为预付款）
        total_receivable = contract.total_amount * Decimal('0.10')
        
        # 计算结算金额和类型（实收预付款 - 应收金额）
        # 正数表示需要退款给客户，负数表示客户需要补款
        settlement_amount = total_prepaid - total_receivable
        
        if settlement_amount > 0:
            settlement_type = 'refund'  # 退款（实收 > 应收）
        elif settlement_amount < 0:
            settlement_type = 'supplement'  # 补款（实收 < 应收）
        else:
            settlement_type = 'balanced'  # 平衡，无需退补
        
        # 生成结算单号
        settlement_no = f"JS{datetime.datetime.now().strftime('%Y%m%d')}{str(uuid.uuid4().int)[:6]}"
        
        # 创建结算记录
        settlement = ContractSettlement.objects.create(
            settlement_no=settlement_no,
            settlement_date=timezone.now().date(),
            operator=operator,
            contract=contract,
            total_receivable=total_receivable,
            total_prepaid=total_prepaid,
            settlement_amount=settlement_amount,
            settlement_type=settlement_type,
            status='completed',  # 直接设为已完成
            remark=f"合同终止，预付款一次性结算。合同总额：{contract.total_amount}，预付比例：10%，应收预付款：{total_receivable}，实收预付款：{total_prepaid}"
        )
        
        # 注意：合同终止结算不创建核销记录，仅创建结算记录用于记录结算信息
        
        return {
            'success': True,
            'settlement_no': settlement_no,
            'settlement_type': settlement_type,
            'settlement_amount': settlement_amount
        }