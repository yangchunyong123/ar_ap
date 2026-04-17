"""
Django管理命令：调试合同2023YLD10381的数据异常问题
"""
from django.core.management.base import BaseCommand
from apps.finance_app.models import WriteOffItem, WriteOff, SalesContract
from django.db.models import Q, Sum


class Command(BaseCommand):
    help = '调试合同2023YLD10381的核销明细数据'

    def handle(self, *args, **options):
        contract_no = '2023YLD10381'
        
        self.stdout.write(f"\n=== 调试合同 {contract_no} 的核销明细数据 ===\n")
        
        # 1. 查询所有相关的核销明细
        writeoff_items = WriteOffItem.objects.filter(
            Q(contract__contract_no=contract_no)
        ).select_related('writeoff', 'contract', 'payment', 'order', 'delivery')
        
        self.stdout.write(f"找到 {writeoff_items.count()} 条核销明细记录:\n")
        
        total_amount = 0
        receivable_amount = 0
        non_receivable_amount = 0
        
        for i, item in enumerate(writeoff_items, 1):
            self.stdout.write(f"记录 {i}:")
            self.stdout.write(f"  ID: {item.id}")
            self.stdout.write(f"  金额: {item.amount}")
            self.stdout.write(f"  核销类型: {item.writeoff_type}")
            self.stdout.write(f"  是否应收: {item.is_receivable}")
            self.stdout.write(f"  合同编号: {item.contract.contract_no if item.contract else 'N/A'}")
            self.stdout.write(f"  核销单状态: {item.writeoff.status if item.writeoff else 'N/A'}")
            self.stdout.write(f"  核销单类型: {item.writeoff.type if item.writeoff else 'N/A'}")
            self.stdout.write(f"  付款类型: {item.writeoff_type}")
            self.stdout.write(f"  创建时间: {item.created_at}")
            self.stdout.write("")
            
            total_amount += item.amount or 0
            if item.is_receivable:
                receivable_amount += item.amount or 0
            else:
                non_receivable_amount += item.amount or 0
        
        self.stdout.write(f"统计信息:")
        self.stdout.write(f"  总金额: {total_amount}")
        self.stdout.write(f"  应收金额 (is_receivable=True): {receivable_amount}")
        self.stdout.write(f"  非应收金额 (is_receivable=False): {non_receivable_amount}")
        
        # 2. 查询合同信息
        try:
            contract = SalesContract.objects.get(contract_no=contract_no)
            self.stdout.write(f"\n合同信息:")
            self.stdout.write(f"  合同编号: {contract.contract_no}")
            self.stdout.write(f"  合同金额: {contract.total_amount}")
            self.stdout.write(f"  客户: {contract.contract_name}")
        except SalesContract.DoesNotExist:
            self.stdout.write(f"\n未找到合同 {contract_no}")
        
        # 3. 按核销类型统计
        self.stdout.write(f"\n按核销类型统计:")
        writeoff_types = writeoff_items.values('writeoff_type').annotate(
            total=Sum('amount')
        ).order_by('writeoff_type')
        
        for wt in writeoff_types:
            self.stdout.write(f"  {wt['writeoff_type']}: {wt['total']}")
        
        # 4. 按核销状态统计
        self.stdout.write(f"\n按核销状态统计:")
        status_stats = writeoff_items.values('writeoff__status').annotate(
            total=Sum('amount')
        ).order_by('writeoff__status')
        
        for stat in status_stats:
            self.stdout.write(f"  {stat['writeoff__status']}: {stat['total']}")
        
        self.stdout.write(f"\n=== 调试完成 ===\n")