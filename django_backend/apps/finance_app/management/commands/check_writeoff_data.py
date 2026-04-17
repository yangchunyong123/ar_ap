from django.core.management.base import BaseCommand
from apps.finance_app.models import WriteOffItem
from apps.finance_app.serializers import WriteOffItemSerializer


class Command(BaseCommand):
    help = '检查核销数据的前端处理逻辑'

    def handle(self, *args, **options):
        contract_no = '2024YLD10003'
        writeoff_items = WriteOffItem.objects.filter(
            contract__contract_no=contract_no,
            writeoff__status='confirmed'
        ).select_related('writeoff', 'contract')

        self.stdout.write(f'合同 {contract_no} 的核销记录总数: {writeoff_items.count()}')

        for item in writeoff_items:
            serializer = WriteOffItemSerializer(item)
            data = serializer.data
            
            self.stdout.write(f'\n--- 核销记录 ID: {item.id} ---')
            self.stdout.write(f'amount: {data.get("amount")}')
            self.stdout.write(f'writeoff_type: {data.get("writeoff_type")}')
            self.stdout.write(f'is_receivable: {data.get("is_receivable")}')
            self.stdout.write(f'writeoff_details: {data.get("writeoff_details")}')
            
            # 模拟前端逻辑
            amount = float(data.get('amount', 0))
            writeoff_type = data.get('writeoff_type')
            is_receivable = data.get('is_receivable')
            writeoff_details = data.get('writeoff_details', {})
            writeoff_status = writeoff_details.get('status') if writeoff_details else None
            
            skip_receivable = is_receivable or writeoff_type == 'receivable'
            skip_cancelled = writeoff_status == 'cancelled'
            
            self.stdout.write(f'跳过应收账款条件: {skip_receivable}')
            self.stdout.write(f'跳过已取消条件: {skip_cancelled}')
            self.stdout.write(f'最终是否会被跳过: {skip_receivable or skip_cancelled}')
            self.stdout.write(f'是否会被累计: {not (skip_receivable or skip_cancelled)}')