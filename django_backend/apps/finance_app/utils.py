from decimal import Decimal
from django.db.models import Sum, Q
from .models import WriteOff, WriteOffItem, SalesDelivery, Payment
from datetime import datetime, timedelta


def calculate_receivable_stats():
    """
    计算应收账款统计信息
    """
    # 获取所有有应收账款的核销记录
    receivables = WriteOff.objects.filter(has_receivable=True)

    # 计算统计数据
    total_amount = receivables.aggregate(
        total=Sum('total_batch_value')
    )['total'] or Decimal('0.00')

    received_amount = receivables.aggregate(
        received=Sum('total_verified_amount')
    )['received'] or Decimal('0.00')

    pending_amount = receivables.aggregate(
        pending=Sum('receivable_amount')
    )['pending'] or Decimal('0.00')

    # 计算逾期金额（超过30天的应收账款）
    thirty_days_ago = datetime.now().date() - timedelta(days=30)
    overdue_amount = receivables.filter(
        writeoff_date__lt=thirty_days_ago
    ).aggregate(
        overdue=Sum('receivable_amount')
    )['overdue'] or Decimal('0.00')

    return {
        'total_amount': float(total_amount),
        'received_amount': float(received_amount),
        'pending_amount': float(pending_amount),
        'overdue_amount': float(overdue_amount),
    }


def determine_receivable_status(receivable_amount, total_batch_value):
    """
    确定应收账款状态
    """
    if receivable_amount <= 0:
        return 'completed'  # 已完成
    elif receivable_amount < total_batch_value:
        return 'partial'  # 部分收款
    else:
        return 'pending'  # 待收款


def calculate_overdue_days(writeoff_date):
    """
    计算逾期天数
    """
    if not writeoff_date:
        return 0

    days_diff = (datetime.now().date() - writeoff_date).days
    return max(0, days_diff - 30)  # 超过30天才算逾期


def build_receivables_from_verifications(verify_records):
    """
    从核销记录构建应收账款数据
    """
    receivables = []

    for record in verify_records:
        if record.get('has_receivable', False):
            receivable = {
                'id': record['id'],
                'customer_name': record['customer_name'],
                'contract_no': record['contract_no'],
                'total_amount': float(record['total_batch_value']),
                'received_amount': float(record['total_verified_amount']),
                'remain_amount': float(record['receivable_amount']),
                'due_date': record['writeoff_date'],
                'status': determine_receivable_status(
                    record['receivable_amount'],
                    record['total_batch_value']
                ),
                'overdue_days': calculate_overdue_days(record['writeoff_date']),
                'receivable_percentage': float(record['receivable_percentage']),
                'writeoff_id': record['id'],
                'contract_id': record.get('contract_id'),
            }
            receivables.append(receivable)

    return receivables


def update_receivable_from_delivery(delivery_id):
    """
    根据发货记录更新应收账款
    """
    try:
        delivery = SalesDelivery.objects.get(id=delivery_id)

        # 直接使用批次货值作为应收金额，不再使用固定比例计算
        batch_value = delivery.amount
        receivable_amount = batch_value
        # 计算实际应收比例（100%）
        receivable_percentage = Decimal('100.00')

        # 查找或创建核销记录
        writeoff, created = WriteOff.objects.get_or_create(
            writeoff_id=delivery.writeoff_id,
            defaults={
                'writeoff_no': f'HX{datetime.now().strftime("%Y%m%d")}{delivery.id}',
                'writeoff_date': delivery.created_at.date(),
                'operator_id': delivery.login_id,
                'type': 'writeoff',
                'status': 'confirmed',
                'amount': batch_value - receivable_amount,
                'contract_no': delivery.htbh,
                'customer_name': '客户名称',  # 需要从合同获取
                'payment_id': delivery.writeoff_id,
                'remark': f'发货批次{delivery.batch_no}应收账款',
                'has_receivable': True,
                'total_batch_value': batch_value,
                'total_verified_amount': batch_value - receivable_amount,
                'receivable_amount': receivable_amount,
                'receivable_percentage': receivable_percentage,
            }
        )

        if not created:
            # 更新现有记录
            writeoff.total_batch_value = batch_value
            writeoff.receivable_amount = receivable_amount
            writeoff.receivable_percentage = receivable_percentage
            writeoff.save()

        # 创建或更新核销明细
        item, created = WriteOffItem.objects.get_or_create(
            writeoff=writeoff,
            delivery_id=delivery_id,
            defaults={
                'payment_id': delivery.writeoff_id,
                'amount': batch_value - receivable_amount,
                'writeoff_type': 'receivable',
                'is_receivable': True,
                'batch_value': batch_value,
                'receivable_percentage': receivable_percentage,
                'description': f'发货批次{delivery.batch_no}应收账款核销',
            }
        )

        if not created:
            item.batch_value = batch_value
            item.receivable_percentage = receivable_percentage
            item.save()

        return writeoff

    except SalesDelivery.DoesNotExist:
        return None