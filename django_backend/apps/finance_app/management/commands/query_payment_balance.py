"""
Django管理命令：查询合同和客户的到款金额和可用余额
"""
from django.core.management.base import BaseCommand
from apps.finance_app.services.validation_service import ValidationService
from apps.finance_app.models import Customer, Payment


class Command(BaseCommand):
    help = '查询合同和客户的到款金额和可用余额'

    def add_arguments(self, parser):
        parser.add_argument(
            '--contract-no',
            type=str,
            help='合同编号',
            default='2024YLD10003'
        )
        parser.add_argument(
            '--customer-name',
            type=str,
            help='客户名称',
            default='曲阳县永泽光伏设备销售有限公司'
        )

    def handle(self, *args, **options):
        contract_no = options['contract_no']
        customer_name = options['customer_name']
        
        self.stdout.write(f"\n=== 查询合同和客户的到款金额和可用余额 ===\n")
        self.stdout.write(f"合同编号: {contract_no}")
        self.stdout.write(f"客户名称: {customer_name}\n")
        
        # 先查找客户，显示调试信息
        self.stdout.write("查找客户...")
        customers = Customer.objects.filter(name__icontains=customer_name)
        if customers.exists():
            self.stdout.write(f"找到 {customers.count()} 个匹配的客户:")
            for c in customers:
                self.stdout.write(f"  - ID: {c.id}, 名称: {c.name}")
        else:
            # 尝试精确匹配
            try:
                customer = Customer.objects.get(name=customer_name)
                self.stdout.write(f"找到客户: ID={customer.id}, 名称={customer.name}")
            except Customer.DoesNotExist:
                self.stdout.write(self.style.WARNING(f"未找到客户: {customer_name}"))
                # 列出所有客户供参考
                all_customers = Customer.objects.all()[:10]
                if all_customers.exists():
                    self.stdout.write("\n前10个客户列表供参考:")
                    for c in all_customers:
                        self.stdout.write(f"  - {c.name}")
        
        # 检查该客户是否有到款记录
        try:
            customer = Customer.objects.get(name=customer_name)
            payments_count = Payment.objects.filter(customer_id=customer.id).count()
            self.stdout.write(f"\n客户ID {customer.id} 的到款记录数: {payments_count}")
            
            if contract_no:
                payments_with_contract = Payment.objects.filter(
                    customer_id=customer.id,
                    contract__contract_no=contract_no
                ).count()
                self.stdout.write(f"关联合同 {contract_no} 的到款记录数: {payments_with_contract}")
        except Customer.DoesNotExist:
            pass
        
        self.stdout.write("\n" + "="*50 + "\n")
        
        # 创建验证服务实例
        validation_service = ValidationService()
        
        # 查询到款金额和可用余额
        result = validation_service.query_payment_balance(contract_no, customer_name)
        
        # 输出结果
        if result['errors']:
            self.stdout.write(self.style.ERROR("查询错误:"))
            for error in result['errors']:
                self.stdout.write(self.style.ERROR(f"  - {error}"))
            return
        
        self.stdout.write(f"客户ID: {result['customer_id']}")
        self.stdout.write(f"\n总到款金额: {result['total_amount']}")
        self.stdout.write(f"总已核销金额: {result['total_writeoff_amount']}")
        self.stdout.write(f"可用余额: {result['available_balance']}")
        
        if result['payments']:
            self.stdout.write(f"\n到款明细 ({len(result['payments'])} 条记录):")
            self.stdout.write("-" * 100)
            for i, payment in enumerate(result['payments'], 1):
                self.stdout.write(f"\n记录 {i}:")
                self.stdout.write(f"  到款ID: {payment['payment_id']}")
                self.stdout.write(f"  到款金额: {payment['amount']}")
                self.stdout.write(f"  已核销金额: {payment['writeoff_amount']}")
                self.stdout.write(f"  可用余额: {payment['available_balance']}")
                self.stdout.write(f"  到款日期: {payment['payment_date']}")
                self.stdout.write(f"  到款类型: {payment['type']}")
                self.stdout.write(f"  状态: {payment['status']}")
                if payment['contract_no']:
                    self.stdout.write(f"  关联合同: {payment['contract_no']}")
        else:
            self.stdout.write(self.style.WARNING("\n未找到相关的到款记录"))
        
        self.stdout.write(f"\n=== 查询完成 ===\n")

