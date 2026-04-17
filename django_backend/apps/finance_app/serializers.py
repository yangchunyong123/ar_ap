from rest_framework import serializers
from .models import (
    Customer, SalesContract, SalesOrder, SalesDelivery,
    Payment, WriteOff, WriteOffItem, User, CustomerPaymentRatio, ContractSettlement,
    ContractAmendment, PrepaymentWriteOff, SupplementaryPayment
)
from rest_framework.exceptions import ValidationError
from django.db.models import Sum, Q
from decimal import Decimal, ROUND_HALF_UP


class UserSerializer(serializers.ModelSerializer):
    """
    用户序列化器
    用于序列化和反序列化用户信息
    """

    class Meta:
        model = User
        fields = ['id', 'email','username', 'status']  # 不包含密码字段
        read_only_fields = ['id', 'create_time']  # 只读字段


class CustomerSerializer(serializers.ModelSerializer):
    """
    客户信息序列化器
    用于客户信息的序列化和反序列化
    """

    class Meta:
        model = Customer
        fields = '__all__'  # 序列化所有字段


class SalesContractSerializer(serializers.ModelSerializer):
    """
    销售合同序列化器
    包含合同基本信息以及关联的客户名称
    """
    customer_name = serializers.CharField(source='contract_name', read_only=True)  # 客户名称，只读字段

    class Meta:
        model = SalesContract
        fields = '__all__'


class SalesOrderSerializer(serializers.ModelSerializer):
    """
    销售订单序列化器
    包含订单信息以及关联的合同编号和客户名称
    """
    contract_no = serializers.CharField(source='contract.contract_no', read_only=True)  # 关联合同编号，只读
    customer_name = serializers.CharField(source='contract.contract_name', read_only=True)  # 客户名称，只读

    class Meta:
        model = SalesOrder
        fields = '__all__'


class SalesDeliverySerializer(serializers.ModelSerializer):
    """
    销售发货序列化器
    包含发货信息以及关联的订单、合同和客户信息
    """
    order_no = serializers.CharField(source='order.order_no', read_only=True)  # 关联订单编号，只读
    contract_no = serializers.CharField(source='order.contract.contract_no', read_only=True)  # 关联合同编号，只读
    customer_name = serializers.CharField(source='order.contract.customer.name', read_only=True)  # 客户名称，只读


    class Meta:
        model = SalesDelivery
        fields = '__all__'


class PaymentSerializer(serializers.ModelSerializer):
    """
    销售到款序列化器
    包含收款信息以及关联的客户、合同和订单信息
    """
    customer_name = serializers.CharField(source='customer.name', read_only=True)  # 客户名称，只读
    contract_no = serializers.CharField(source='contract.contract_no', read_only=True, allow_null=True)  # 关联合同编号，可为空
    order_no = serializers.CharField(source='order.order_no', read_only=True, allow_null=True)  # 关联订单编号，可为空

    class Meta:
        model = Payment
        fields = '__all__'


class WriteOffItemSerializer(serializers.ModelSerializer):
    """
    核销明细序列化器
    包含核销明细信息以及关联的各种单据编号
    """
    payment_id = serializers.IntegerField(source='payment.id', read_only=True)  # 关联收款ID（Payment模型没有payment_no字段）
    contract_no = serializers.CharField(source='contract.contract_no', read_only=True, allow_null=True)  # 关联合同编号，可为空
    order_no = serializers.CharField(source='order.order_no', read_only=True, allow_null=True)  # 关联订单编号，可为空
    delivery_no = serializers.CharField(source='delivery.delivery_no', read_only=True, allow_null=True)  # 关联发货单号，可为空

    # 应收账款相关字段
    is_receivable = serializers.BooleanField(default=False)  # 是否为应收账款记录
    batch_value = serializers.DecimalField(max_digits=12, decimal_places=2, default=0)  # 批次货值
    receivable_percentage = serializers.DecimalField(max_digits=12, decimal_places=2, default=0)  # 应收比例
    remaining_prepayment = serializers.DecimalField(max_digits=12, decimal_places=2, allow_null=True, required=False)
    remaining_material = serializers.DecimalField(max_digits=12, decimal_places=2, allow_null=True, required=False)

    # 添加批次核销相关字段
    is_batch_related = serializers.BooleanField(default=False)  # 是否批次相关核销
    batch_verification_type = serializers.CharField(allow_null=True, required=False)  # 批次核销类型
    ratio_percentage = serializers.DecimalField(max_digits=5, decimal_places=2, default=0)  # 核销比例
    description = serializers.CharField(allow_null=True, required=False)  # 核销说明
    
    # 添加核销记录的详细信息
    writeoff_details = serializers.SerializerMethodField()  # 核销记录详细信息
    
    def get_writeoff_details(self, obj):
        """获取核销记录的详细信息"""
        if obj.writeoff:
            return {
                'id': obj.writeoff.id,
                'writeoff_no': obj.writeoff.writeoff_no,
                'status': obj.writeoff.status,
                'type': obj.writeoff.type,
                'writeoff_date': obj.writeoff.writeoff_date,
                'remark': obj.writeoff.remark
            }
 
    def to_internal_value(self, data):
        """
        自定义数据验证，对金额字段进行四舍五入处理
        """
        from decimal import Decimal, ROUND_HALF_UP
        
        # 处理amount字段，确保不超过2位小数
        if 'amount' in data and data['amount'] is not None:
            try:
                amount_decimal = Decimal(str(data['amount']))
                # 四舍五入到2位小数
                data['amount'] = str(amount_decimal.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))
            except (ValueError, TypeError):
                pass  # 如果转换失败，让后续验证处理
        
        # 处理batch_value字段
        if 'batch_value' in data and data['batch_value'] is not None:
            try:
                batch_value_decimal = Decimal(str(data['batch_value']))
                data['batch_value'] = str(batch_value_decimal.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))
            except (ValueError, TypeError):
                pass
        
        if 'remaining_prepayment' in data and data['remaining_prepayment'] is not None:
            try:
                remaining_prepayment_decimal = Decimal(str(data['remaining_prepayment']))
                data['remaining_prepayment'] = str(remaining_prepayment_decimal.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))
            except (ValueError, TypeError):
                pass
        
        if 'remaining_material' in data and data['remaining_material'] is not None:
            try:
                remaining_material_decimal = Decimal(str(data['remaining_material']))
                data['remaining_material'] = str(remaining_material_decimal.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))
            except (ValueError, TypeError):
                pass
        
        return super().to_internal_value(data)

    class Meta:
        model = WriteOffItem
        fields = '__all__'


class WriteOffSerializer(serializers.ModelSerializer):
    """
    核销记录序列化器
    包含核销记录信息、核销明细、操作人和原始核销记录信息
    """
    items = WriteOffItemSerializer(many=True, read_only=True)  # 核销明细列表，只读
    operator = UserSerializer(read_only=True)  # 操作人完整信息，只读
    operator_department = serializers.CharField(source='operator.department', read_only=True)  # 操作人部门，只读
    original_writeoff_no = serializers.CharField(source='original_writeoff.writeoff_no', read_only=True,
                                                 allow_null=True)  # 原始核销单号，可为空

    # 获取关联的付款信息
    payment_details = serializers.SerializerMethodField()
    # 获取关联的出库信息
    delivery_details = serializers.SerializerMethodField()
    # 获取关联得合同信息
    contract_details = serializers.SerializerMethodField()

    # 应收账款信息
    receivable_info = serializers.SerializerMethodField()
    
    # 添加合同金额字段
    contract_amount = serializers.SerializerMethodField()
    
    # 添加中文状态显示字段
    status_text = serializers.SerializerMethodField()
    
    # 添加是否已被反核销的标识字段
    is_reversed = serializers.SerializerMethodField()

    def get_is_reversed(self, obj):
        """
        检查该核销记录是否已被反核销
        """
        # 只有正常核销记录才可能被反核销
        if obj.type != 'writeoff':
            return False
        
        # 检查是否存在以该记录为原始核销记录的反核销记录
        from .models import WriteOff
        return WriteOff.objects.filter(original_writeoff=obj).exists()

    def get_payment_details(self, obj):
        # 获取这个核销记录关联的所有payment
        if obj.type == 'reverse' and obj.original_writeoff:
            # 如果是反核销记录，使用原始核销记录的ID来查找关联的WriteOffItem
            writeoff_items = WriteOffItem.objects.filter(writeoff=obj.original_writeoff.id)
        else:
            # 否则，使用当前核销记录的ID
            writeoff_items = WriteOffItem.objects.filter(writeoff=obj.id)
        payment_ids = writeoff_items.values_list('payment', flat=True).distinct()
        if payment_ids:
            payments = Payment.objects.filter(id__in=payment_ids)
            return PaymentSerializer(payments, many=True).data
        return None

    def get_delivery_details(self, obj):
        """查询该核销记录关联的所有出库记录"""
        # 通过writeoff_id查找所有关联的WriteOffItem

        if obj.type == 'reverse' and obj.original_writeoff:
            # 如果是反核销记录，使用原始核销记录的ID来查找关联的出的库记录
            writeoff_items = WriteOffItem.objects.filter(writeoff=obj.original_writeoff.id)
        else:
            # 否则，使用当前核销记录的ID
            writeoff_items = WriteOffItem.objects.filter(writeoff=obj.id)

        # 从WriteOffItem中提取所有非空的delivery_id
        delivery_ids = writeoff_items.exclude(writeoff_id__isnull=True).values_list('writeoff_id', flat=True).distinct()
        if delivery_ids:
            # 查询所有相关的出库记录
            deliveries = SalesDelivery.objects.filter(writeoff_id__in=delivery_ids)
            return SalesDeliverySerializer(deliveries, many=True).data
        return []

    def get_contract_details(self, obj):
        """查询该核销记录关联的所有合同记录"""
        # 首先获取所有关联的WriteOffItem
        if obj.type == 'reverse' and obj.original_writeoff:
            # 如果是反核销记录，使用原始核销记录的ID来查找关联的合同记录
            writeoff_items = WriteOffItem.objects.filter(writeoff=obj.original_writeoff.id)
        else:
            # 否则，使用当前核销记录的ID
            writeoff_items = WriteOffItem.objects.filter(writeoff=obj.id)

        # 从WriteOffItem中提取所有非空的contract_id
        contract_ids = writeoff_items.exclude(contract__isnull=True).values_list('contract', flat=True).distinct()

        if contract_ids:
            # 查询所有相关的合同记录
            contracts = SalesContract.objects.filter(id__in=contract_ids)

            return SalesContractSerializer(contracts, many=True).data
        return []

    def get_receivable_info(self, obj):
        """获取应收账款信息"""
        if not obj.has_receivable:
            return None

        # 获取应收账款相关信息
        return {
            'has_receivable': obj.has_receivable,
            'total_batch_value': float(obj.total_batch_value),
            'total_verified_amount': float(obj.total_verified_amount),
            'receivable_amount': float(obj.receivable_amount),
            'receivable_percentage': float(obj.receivable_percentage),
        }

    def get_contract_amount(self, obj):
        """获取合同金额"""
        try:
            contract_amount = 0.0
            
            # 1. 尝试从当前记录的合同编号获取
            if obj.contract_no and obj.contract_no != '无合同' and obj.contract_no != '0':
                clean_contract_no = obj.contract_no.strip()
                contract = SalesContract.objects.filter(contract_no=clean_contract_no).first()
                if contract:
                    contract_amount = float(contract.total_amount)
            
            # 2. 如果未找到且有关联Payment，尝试从Payment获取
            if contract_amount == 0.0 and obj.payment_id:
                try:
                    payment = Payment.objects.filter(id=obj.payment_id).first()
                    if payment and payment.contract:
                        contract_amount = float(payment.contract.total_amount)
                except Exception:
                    pass
                    
            return contract_amount
        except Exception as e:
            return 0.0

    def get_receivable_amount(self, obj):
        """获取应收账款金额"""
        try:
            # 1. 如果数据库中有值，直接返回
            if obj.receivable_amount and obj.receivable_amount > 0:
                return float(obj.receivable_amount)
            
            # 2. 否则尝试实时计算
            contract_amount = self.get_contract_amount(obj)
            if contract_amount > 0:
                # 获取客户名称
                customer_name = obj.customer_name
                if not customer_name and obj.payment_id:
                    payment = Payment.objects.filter(id=obj.payment_id).first()
                    if payment and payment.customer:
                        customer_name = payment.customer.name
                
                if customer_name:
                    # 获取比例配置
                    ratio_config = CustomerPaymentRatio.objects.filter(customer_name=customer_name).first()
                    if ratio_config:
                        # 优先使用质保金比例作为应收账款比例 (通常质保金就是最后的应收)
                        ratio = ratio_config.warranty_ratio
                        # 如果没有质保金比例，尝试使用验收款
                        if not ratio:
                            ratio = ratio_config.acceptance_ratio
                            
                        if ratio:
                            return float(contract_amount) * (float(ratio) / 100.0)
            
            return 0.0
        except Exception as e:
            return 0.0

    def to_representation(self, instance):
        data = super().to_representation(instance)
        try:
            receivable_raw = data.get('receivable_amount', None)
            receivable_value = None
            if receivable_raw is None or receivable_raw == '':
                receivable_value = 0.0
            else:
                try:
                    receivable_value = float(receivable_raw)
                except Exception:
                    receivable_value = 0.0

            if receivable_value == 0.0:
                computed = self.get_receivable_amount(instance)
                if computed and float(computed) != 0.0:
                    data['receivable_amount'] = f"{float(computed):.2f}"
        except Exception:
            pass
        return data

    def get_status_text(self, obj):
        """获取核销状态的中文显示"""
        status_map = {
            'draft': '草稿',
            'confirmed': '已确认',
            'cancelled': '已取消'
        }
        return status_map.get(obj.status, obj.status)

    # 新增字段：直接映射模型的htbh和customer_name，支持读写（前端可传递，后端可保存）
    contract_no = serializers.CharField(required=False, allow_blank=True)  # 合同编号，非必填
    customer_name = serializers.CharField(required=False, allow_blank=True)  # 客户名称，非必填
    contract_total_amount = serializers.DecimalField(max_digits=12, decimal_places=2, required=False, write_only=True)  # 合同总金额，用于自动创建合同
    remark = serializers.CharField(required=False, allow_blank=True, allow_null=True)  # 备注，非必填
    payment_id = serializers.IntegerField(required=True)  # 到款id，必填
    operator_id = serializers.IntegerField(required=True)


    class Meta:
        model = WriteOff
        fields = '__all__'

    def to_internal_value(self, data):
        """
        重写数据验证方法，对金额字段进行四舍五入处理
        """
        # 处理核销总金额
        if 'amount' in data and data['amount'] is not None:
            data['amount'] = round(Decimal(str(data['amount'])), 2)
        
        # 处理批次货值
        if 'total_batch_value' in data and data['total_batch_value'] is not None:
            data['total_batch_value'] = round(Decimal(str(data['total_batch_value'])), 2)
        
        # 处理已核销金额
        if 'total_verified_amount' in data and data['total_verified_amount'] is not None:
            data['total_verified_amount'] = round(Decimal(str(data['total_verified_amount'])), 2)
        
        # 处理应收金额
        if 'receivable_amount' in data and data['receivable_amount'] is not None:
            data['receivable_amount'] = round(Decimal(str(data['receivable_amount'])), 2)
        
        return super().to_internal_value(data)

    def create(self, validated_data):
        """
        重写创建方法，支持同时创建核销记录和核销明细
        包含应收金额自动计算逻辑：应收金额=批次货值-（已核销预收+已核销备料款+已核销货款）
        """
        contract_total_amount = validated_data.pop('contract_total_amount', 0)
        items_data = self.context.get('items', [])  # 从上下文中获取核销明细数据

        # 检查是否提供了核销明细
        if not items_data:
            raise ValidationError({"items": "核销明细不能为空"})

        # 初始化批次相关变量
        has_receivable = False
        total_batch_value = 0
        total_verified_amount = 0
        receivable_amount = 0
        contract_no = None

        # --- 自动创建缺失的合同记录 (Start) ---
        # 提取所有涉及的合同编号
        unique_contract_nos = set()
        for item in items_data:
            c_no = item.get('contract_no')
            if c_no and c_no != '0' and c_no != '无合同':
                unique_contract_nos.add(c_no.strip())  # 去除空格
        
        # 检查并创建合同
        for c_no in unique_contract_nos:
            if not SalesContract.objects.filter(contract_no=c_no).exists():
                # 获取客户名称
                c_name = validated_data.get('customer_name', '')
                if not c_name:
                    c_name = '自动创建-未命名客户'
                
                # 获取传入的合同总金额
                c_amount = contract_total_amount
                
                try:
                    SalesContract.objects.create(
                        contract_no=c_no,
                        contract_name=c_name,
                        sign_date=datetime.date.today(),
                        total_amount=c_amount,
                        status='0',
                        payment_terms={},
                        writeoff_status='pending'
                    )
                    print(f"自动创建合同成功: {c_no}, 金额: {c_amount}")
                except Exception as e:
                    print(f"自动创建合同失败: {e}")
        # --- 自动创建缺失的合同记录 (End) ---
        
        # 计算核销总金额（排除应收账款记录）
        total_amount = Decimal('0')
        prefer_batch_value = any(
            item.get('use_batch_value_for_receivable') for item in items_data
        )
        for item in items_data:
            is_receivable = item.get('is_receivable', False)
            if not is_receivable:
                total_amount += Decimal(str(item.get('amount', 0)))
            else:
                has_receivable = True
                receivable_amount = round(Decimal(str(item.get('amount', 0))), 2)
            
            # 收集批次相关信息和合同信息
            if item.get('is_batch_related', False):
                batch_value = round(Decimal(str(item.get('batch_value', 0))), 2)
                if batch_value > 0:
                    total_batch_value = max(Decimal(str(total_batch_value)), batch_value)
            
            # 获取合同编号用于计算已核销金额
            if item.get('contract_no') and not contract_no:
                contract_no = item.get('contract_no')

        # 如果存在批次核销，自动计算应收金额
        if total_batch_value > 0 and contract_no:
            # 获取合同金额
            try:
                contract = SalesContract.objects.filter(contract_no=contract_no).first()
                contract_amount = Decimal(str(contract.total_amount)) if contract else Decimal('0')
            except Exception:
                contract_amount = Decimal('0')
            
            # 计算该合同已核销的所有金额（包括本次核销，但不包括应收账款）
            current_verified_amount = sum(
                Decimal(str(item.get('amount', 0))) for item in items_data 
                if not item.get('is_receivable', False)
            )
            
            if prefer_batch_value:
                batch_value_filter = round(Decimal(str(total_batch_value)), 2)
                historical_verified_amounts = WriteOffItem.objects.filter(
                    contract__contract_no=contract_no,
                    writeoff__status='confirmed',
                    writeoff__type='writeoff',
                    is_receivable=False,
                    is_batch_related=True,
                    batch_value=batch_value_filter
                ).exclude(
                    writeoff__in=WriteOff.objects.filter(
                        original_writeoff__isnull=False,
                        type='reverse',
                        status='confirmed'
                    ).values_list('original_writeoff', flat=True)
                ).aggregate(
                    total_verified=Sum('amount')
                )['total_verified'] or Decimal('0')
                total_verified_amounts = historical_verified_amounts + current_verified_amount
                calculated_receivable = Decimal(str(total_batch_value)) - total_verified_amounts
            else:
                historical_verified_amounts = WriteOffItem.objects.filter(
                    contract__contract_no=contract_no,
                    writeoff__status='confirmed',
                    writeoff__type='writeoff',
                    is_receivable=False
                ).exclude(
                    writeoff__in=WriteOff.objects.filter(
                        original_writeoff__isnull=False,
                        type='reverse',
                        status='confirmed'
                    ).values_list('original_writeoff', flat=True)
                ).aggregate(
                    total_verified=Sum('amount')
                )['total_verified'] or Decimal('0')
                
                total_verified_amounts = historical_verified_amounts + current_verified_amount
                
                base_amount = Decimal(str(total_batch_value)) if total_batch_value > 0 else contract_amount
                if base_amount > 0:
                    calculated_receivable = base_amount - total_verified_amounts
                else:
                    calculated_receivable = Decimal('0')
            
            # 应收金额不能为负数
            calculated_receivable = max(Decimal('0'), calculated_receivable)
            
            # 如果计算出的应收金额大于0，且没有手动设置应收金额，则自动创建应收账款记录
            if calculated_receivable > 0 and not has_receivable:
                receivable_amount = round(calculated_receivable, 2)
                has_receivable = True
                
                # 自动添加应收账款明细到items_data
                payment_id = validated_data.get('payment_id') or items_data[0]['payment']
                
                # 计算应收百分比
                if prefer_batch_value:
                    receivable_percentage = float((calculated_receivable / Decimal(str(total_batch_value))) * 100) if total_batch_value > 0 else 0
                    base_amount = Decimal(str(total_batch_value))
                    description = f'自动计算应收账款：批次货值{base_amount} - 已核销{total_verified_amounts} = {calculated_receivable}'
                else:
                    base_amount = Decimal(str(total_batch_value)) if total_batch_value > 0 else contract_amount
                    receivable_percentage = float((calculated_receivable / base_amount) * 100) if base_amount > 0 else 0
                    if total_batch_value > 0:
                        description = f'自动计算应收账款：批次货值{base_amount} - 已核销{total_verified_amounts} = {calculated_receivable}'
                    else:
                        description = f'自动计算应收账款：合同金额{base_amount} - 已核销{total_verified_amounts} = {calculated_receivable}'
                
                receivable_item = {
                    'payment': payment_id,
                    'contract_no': contract_no,
                    'amount': float(round(calculated_receivable, 2)),
                    'writeoff_type': 'receivable',
                    'is_receivable': True,
                    'batch_value': float(round(base_amount, 2)),
                    'receivable_percentage': round(receivable_percentage, 2),
                    'description': description,
                    'is_batch_related': True,
                    'batch_verification_type': 'auto_receivable'
                }
                items_data.append(receivable_item)

        # 检查核销总金额是否为0
        if total_amount <= 0:
            raise ValidationError({"amount": "核销金额必须大于0"})

        # 将总金额添加到validated_data中（四舍五入到2位小数）
        validated_data['amount'] = round(total_amount, 2)
        
        # 根据应收金额动态设置has_receivable字段
        # 当应收金额大于0时设置为True，等于0时设置为False
        validated_data['has_receivable'] = receivable_amount > 0
            
        if 'total_batch_value' in validated_data:
            total_batch_value = validated_data['total_batch_value']
        else:
            validated_data['total_batch_value'] = total_batch_value
            
        if 'total_verified_amount' in validated_data:
            total_verified_amount = validated_data['total_verified_amount']
        else:
            validated_data['total_verified_amount'] = total_amount
            
        if 'receivable_amount' in validated_data:
            receivable_amount = validated_data['receivable_amount']
        else:
            validated_data['receivable_amount'] = receivable_amount
            
        # 设置应收账款比例为100%（应收金额等于批次货值）
        validated_data['receivable_percentage'] = 100.0

        # 创建核销记录
        writeoff = WriteOff.objects.create(**validated_data)

        # 创建核销明细，确保外键字段为实例
        for item_data in items_data:
            amount = round(Decimal(str(item_data.get('amount', 0))), 2)
            is_receivable = item_data.get('is_receivable', False)
            
            # 对于非应收账款记录，验证金额必须大于0
            if not is_receivable and amount <= 0:
                writeoff.delete()
                raise ValidationError({"amount": f"核销明细金额必须大于0，当前值: {amount}"})

            payment = Payment.objects.get(id=item_data['payment'])
            contract = SalesContract.objects.get(contract_no=item_data['contract_no']) if item_data.get('contract_no') else None
            order = SalesOrder.objects.get(id=item_data['order']) if item_data.get('order') else None
            delivery = SalesDelivery.objects.get(id=item_data['delivery']) if item_data.get('delivery') else None

            # 创建核销明细，包括应收账款记录
            WriteOffItem.objects.create(
                writeoff=writeoff,
                payment=payment,
                contract=contract,
                order=order,
                delivery=delivery,
                amount=amount,
                writeoff_type=item_data.get('writeoff_type') or item_data.get('type', 'prepayment'),
                # 批次核销相关字段
                is_batch_related=item_data.get('is_batch_related', False),
                batch_verification_type=item_data.get('batch_verification_type'),
                ratio_percentage=Decimal(str(item_data.get('ratio_percentage', 0))),
                description=item_data.get('description') or item_data.get('remark', ''),  # 支持description和remark字段
                # 应收账款相关字段
                is_receivable=is_receivable,
                batch_value=Decimal(str(item_data.get('batch_value', 0))),
                receivable_percentage=Decimal(str(item_data.get('receivable_percentage', 0))),
                remaining_prepayment=item_data.get('remaining_prepayment'),
                remaining_material=item_data.get('remaining_material')
            )

        return writeoff

        # 根据需求，不再创建应收账款明细
        # 注释掉原有的应收账款创建代码
        # if has_receivable and receivable_amount > 0:
        #     payment = Payment.objects.get(id=validated_data['payment_id'])
        #     WriteOffItem.objects.create(
        #         writeoff=writeoff,
        #         payment=payment,
        #         amount=receivable_amount,
        #         writeoff_type='receivable',
        #         is_receivable=True,
        #         batch_value=total_batch_value,
        #         receivable_percentage=validated_data.get('receivable_percentage', 0),
        #         description=f'批次应收账款，批次货值：{total_batch_value}，应收比例：{validated_data.get("receivable_percentage", 0):.2f}%'
        #     )

        return writeoff


class ReceivableSerializer(serializers.ModelSerializer):
    """
    应收账款序列化器
    专门用于应收账款管理，基于核销记录
    """
    overdue_days = serializers.SerializerMethodField()
    receivable_status = serializers.SerializerMethodField()
    contract_amount = serializers.SerializerMethodField()
    
    # 新增验收款和质保款核销数据字段
    payment_details = serializers.SerializerMethodField()
    acceptance_writeoff_data = serializers.SerializerMethodField()
    warranty_writeoff_data = serializers.SerializerMethodField()

    def get_overdue_days(self, obj):
        """计算逾期天数"""
        from datetime import datetime, timedelta
        if obj.writeoff_date:
            days_diff = (datetime.now().date() - obj.writeoff_date).days
            return max(0, days_diff - 30)  # 超过30天才算逾期
        return 0

    def get_receivable_status(self, obj):
        """
        获取应收账款状态
        修复逻辑：使用与views.py相同的应收金额计算逻辑，汇总同一合同的所有核销记录
        """
        # 获取合同金额
        contract_amount = 0.0
        try:
            if obj.contract_no and obj.contract_no != '无合同':
                contract = SalesContract.objects.filter(contract_no=obj.contract_no).first()
                if contract:
                    contract_amount = float(contract.total_amount)
        except Exception as e:
            contract_amount = 0.0
        
        # 汇总同一合同的所有核销记录（与views.py的分组逻辑保持一致）
        total_verified_amount = 0.0
        total_batch_value = 0.0
        latest_writeoff_date = obj.writeoff_date
        
        if obj.contract_no and obj.contract_no != '无合同':
            # 查询同一合同的所有核销记录，排除cancelled状态的记录
            same_contract_writeoffs = WriteOff.objects.filter(contract_no=obj.contract_no).exclude(status='cancelled')
            for writeoff in same_contract_writeoffs:
                total_verified_amount += float(writeoff.total_verified_amount or 0)
                total_batch_value += float(writeoff.total_batch_value or 0)
                # 获取最新的核销日期
                if writeoff.writeoff_date and (not latest_writeoff_date or writeoff.writeoff_date > latest_writeoff_date):
                    latest_writeoff_date = writeoff.writeoff_date
        else:
            # 如果没有合同编号，只使用当前记录
            total_verified_amount = float(obj.total_verified_amount or 0)
            total_batch_value = float(obj.total_batch_value or 0)
        
        base_amount = total_batch_value if total_batch_value > 0 else contract_amount
        if base_amount > 0:
            calculated_receivable = base_amount - total_verified_amount
            receivable_amount = max(0, calculated_receivable)
        else:
            receivable_amount = 0.0
        
        # 计算逾期天数
        overdue_days = 0
        if latest_writeoff_date:
            from datetime import datetime
            today = datetime.now().date()
            if latest_writeoff_date < today:
                overdue_days = (today - latest_writeoff_date).days
        
        # 优先判断应收金额：如果应收金额为0或接近0，则为已付款
        if receivable_amount <= 0.01:
            return 'completed'
        # 其次判断逾期：如果有应收金额且逾期超过30天，则为逾期
        elif overdue_days > 30:
            return 'overdue'
        # 再判断部分付款：如果有应收金额且已有部分付款，则为部分付款
        elif total_verified_amount > 0:
            return 'partial'
        # 最后为待付款：有应收金额但未付款
        else:
            return 'pending'
    
    def get_contract_amount(self, obj):
        """获取合同金额"""
        try:
            # 通过合同编号查询合同的总金额
            if obj.contract_no and obj.contract_no != '无合同':
                contract = SalesContract.objects.filter(contract_no=obj.contract_no).first()
                if contract:
                    return float(contract.total_amount)
            return 0.0
        except Exception as e:
            return 0.0
    
    def get_payment_details(self, obj):
        """
        获取详细的款项核销信息，包括预付款、备料款、到货款、验收款、质保款
        """
        try:
            if not obj.contract_no or obj.contract_no == '无合同':
                return []
            
            # 获取合同金额和客户付款比例配置
            contract_amount = 0.0
            payment_ratios = {
                'prepayment': 10.0,  # 预付款默认10%
                'material': 20.0,    # 备料款默认20%
                'arrival': 40.0,     # 到货款默认40%
                'acceptance': 20.0,  # 验收款默认20%
                'warranty': 10.0     # 质保款默认10%
            }
            
            # 获取合同金额
            contract = SalesContract.objects.filter(contract_no=obj.contract_no).first()
            if contract:
                contract_amount = float(contract.total_amount)
            
            # 获取客户付款比例配置
            try:
                customer_ratio = CustomerPaymentRatio.objects.filter(
                    customer_name=obj.customer_name,
                    contract_no=obj.contract_no,
                    is_active=True
                ).first()
                
                if not customer_ratio:
                    # 如果没有合同特定配置，查找客户默认配置
                    customer_ratio = CustomerPaymentRatio.objects.filter(
                        customer_name=obj.customer_name,
                        contract_no__isnull=True,
                        is_active=True
                    ).first()
                
                if customer_ratio:
                    payment_ratios = {
                        'prepayment': float(customer_ratio.prepayment_ratio),
                        'material': float(customer_ratio.material_ratio),
                        'arrival': float(customer_ratio.arrival_ratio),
                        'acceptance': float(customer_ratio.acceptance_ratio),
                        'warranty': float(customer_ratio.warranty_ratio)
                    }
            except Exception:
                pass  # 使用默认比例
            
            # 计算各款项预期金额
            expected_amounts = {}
            for payment_type, ratio in payment_ratios.items():
                expected_amounts[payment_type] = round((contract_amount * ratio) / 100, 2)
            
            # 查询该合同的所有核销明细，统计各款项已核销金额
            verified_amounts = {
                'prepayment': 0.0,
                'material': 0.0,
                'arrival': 0.0,
                'acceptance': 0.0,
                'warranty': 0.0
            }
            
            # 查询所有相关的核销明细
            writeoff_items = WriteOffItem.objects.filter(
                contract__contract_no=obj.contract_no,
                writeoff__status='confirmed',
                writeoff__type='writeoff',
                is_receivable=False  # 排除应收账款记录
            ).exclude(
                # 排除已被反核销的记录
                writeoff__in=WriteOff.objects.filter(
                    original_writeoff__isnull=False,
                    type='reverse',
                    status='confirmed'
                ).values_list('original_writeoff', flat=True)
            )
            
            for item in writeoff_items:
                writeoff_type = item.writeoff_type
                amount = float(item.amount or 0)
                
                if writeoff_type in verified_amounts:
                    verified_amounts[writeoff_type] += amount
                else:
                    # 如果类型不匹配，可能是旧数据，尝试根据payment类型映射
                    payment = item.payment
                    if payment and payment.type in verified_amounts:
                        verified_amounts[payment.type] += amount
            
            # 构建返回数据
            payment_details = []
            type_names = {
                'prepayment': '预付款',
                'material': '备料款',
                'arrival': '到货款',
                'acceptance': '验收款',
                'warranty': '质保款'
            }
            
            for payment_type in ['prepayment', 'material', 'arrival', 'acceptance', 'warranty']:
                expected = expected_amounts.get(payment_type, 0.0)
                verified = verified_amounts.get(payment_type, 0.0)
                remaining = max(0.0, expected - verified)
                progress_percent = round((verified / expected * 100), 2) if expected > 0 else 0.0
                
                payment_details.append({
                    'type': payment_type,
                    'type_name': type_names[payment_type],
                    'expected_amount': expected,
                    'verified_amount': verified,
                    'remaining_amount': remaining,
                    'progress_percent': min(100.0, progress_percent),
                    'ratio_percent': payment_ratios.get(payment_type, 0.0)
                })
            
            return payment_details
            
        except Exception as e:
            return []
    
    def get_acceptance_writeoff_data(self, obj):
        """
        获取验收款核销数据
        """
        try:
            payment_details = self.get_payment_details(obj)
            for detail in payment_details:
                if detail['type'] == 'acceptance':
                    return detail
            return {
                'type': 'acceptance',
                'type_name': '验收款',
                'expected_amount': 0.0,
                'verified_amount': 0.0,
                'remaining_amount': 0.0,
                'progress_percent': 0.0,
                'ratio_percent': 20.0
            }
        except Exception:
            return {
                'type': 'acceptance',
                'type_name': '验收款',
                'expected_amount': 0.0,
                'verified_amount': 0.0,
                'remaining_amount': 0.0,
                'progress_percent': 0.0,
                'ratio_percent': 20.0
            }
    
    def get_warranty_writeoff_data(self, obj):
        """
        获取质保款核销数据
        """
        try:
            payment_details = self.get_payment_details(obj)
            for detail in payment_details:
                if detail['type'] == 'warranty':
                    return detail
            return {
                'type': 'warranty',
                'type_name': '质保款',
                'expected_amount': 0.0,
                'verified_amount': 0.0,
                'remaining_amount': 0.0,
                'progress_percent': 0.0,
                'ratio_percent': 10.0
            }
        except Exception:
            return {
                'type': 'warranty',
                'type_name': '质保款',
                'expected_amount': 0.0,
                'verified_amount': 0.0,
                'remaining_amount': 0.0,
                'progress_percent': 0.0,
                'ratio_percent': 10.0
            }

    class Meta:
        model = WriteOff
        fields = [
            'id', 'customer_name', 'contract_no', 'total_batch_value',
            'total_verified_amount', 'receivable_amount', 'receivable_percentage',
            'writeoff_date', 'due_date', 'status', 'overdue_days', 'receivable_status', 'contract_amount',
            'payment_details', 'acceptance_writeoff_data', 'warranty_writeoff_data'
        ]


class CustomerPaymentRatioSerializer(serializers.ModelSerializer):
    """
    客户付款比例配置序列化器
    用于管理客户的付款比例配置
    """

    # 添加计算字段
    total_ratio = serializers.SerializerMethodField(read_only=True)
    config_type_display = serializers.SerializerMethodField(read_only=True)
    status_display = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = CustomerPaymentRatio
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_total_ratio(self, obj):
        """计算所有比例的总和"""
        return float(
            obj.prepayment_ratio +
            obj.material_ratio +
            obj.arrival_ratio +
            obj.acceptance_ratio +
            obj.warranty_ratio
        )

    def get_config_type_display(self, obj):
        """获取配置类型显示名称"""
        if obj.customer_name == '系统默认':
            return '系统默认配置'
        elif obj.contract_no:
            return '合同专用配置'
        elif obj.is_default:
            return '客户默认配置'
        else:
            return '客户自定义配置'

    def get_status_display(self, obj):
        """获取状态显示名称"""
        if obj.is_active:
            return '已启用'
        else:
            return '已禁用'

    def validate(self, data):
        """
        验证所有比例之和是否等于100%
        验证客户名称和合同编号的唯一性
        """
        # 验证比例总和
        total_ratio = (
            data.get('prepayment_ratio', 0) +
            data.get('material_ratio', 0) +
            data.get('arrival_ratio', 0) +
            data.get('acceptance_ratio', 0) +
            data.get('warranty_ratio', 0)
        )

        if total_ratio != 100:
            raise serializers.ValidationError({
                'ratio_error': f'所有付款比例之和必须等于100%，当前为{total_ratio}%'
            })

        # 验证各个比例的值范围
        ratio_fields = [
            ('prepayment_ratio', '预付款比例'),
            ('material_ratio', '备料款比例'),
            ('arrival_ratio', '到货款比例'),
            ('acceptance_ratio', '验收款比例'),
            ('warranty_ratio', '质保款比例')
        ]

        for field_name, field_display in ratio_fields:
            value = data.get(field_name, 0)
            if value < 0 or value > 100:
                raise serializers.ValidationError({
                    field_name: f'{field_display}必须在 0-100 之间'
                })

        # 验证客户名称
        customer_name = data.get('customer_name')
        if customer_name:
            # 禁止创建多个系统默认配置
            if customer_name == '系统默认' and not self.instance:
                existing_system_default = CustomerPaymentRatio.objects.filter(
                    customer_name='系统默认'
                ).exists()

                if existing_system_default:
                    raise serializers.ValidationError({
                        'customer_name': '系统默认配置已存在，不能重复创建'
                    })

            # 验证唯一性（新建时）
            if not self.instance:
                contract_no = data.get('contract_no')
                existing = CustomerPaymentRatio.objects.filter(
                    customer_name=customer_name,
                    contract_no=contract_no
                ).exists()

                if existing:
                    if contract_no:
                        raise serializers.ValidationError({
                            'duplicate': f'客户 {customer_name} 的合同 {contract_no} 配置已存在'
                        })
                    else:
                        raise serializers.ValidationError({
                            'duplicate': f'客户 {customer_name} 的默认配置已存在'
                        })

        # 验证合同编号格式（如果有的话）
        contract_no = data.get('contract_no')
        if contract_no:
            # 可以添加合同编号格式验证
            if len(contract_no.strip()) < 3:
                raise serializers.ValidationError({
                    'contract_no': '合同编号长度不能少于3个字符'
                })

        return data

    def validate_customer_name(self, value):
        """验证客户名称"""
        if not value or not value.strip():
            raise serializers.ValidationError('客户名称不能为空')

        # 限制客户名称长度
        if len(value.strip()) > 200:
            raise serializers.ValidationError('客户名称长度不能超过200个字符')

        return value.strip()

    def validate_contract_no(self, value):
        """验证合同编号"""
        if value:
            value = value.strip()
            if len(value) > 100:
                raise serializers.ValidationError('合同编号长度不能超过100个字符')

        return value if value else None

    def validate_remark(self, value):
        """验证备注"""
        if value and len(value) > 500:
            raise serializers.ValidationError('备注长度不能超过500个字符')

        return value

    def create(self, validated_data):
        """
        创建客户付款比例配置
        自动处理默认配置设置
        """
        # 如果设置为默认配置，需要取消同客户的其他默认配置
        if validated_data.get('is_default', False):
            CustomerPaymentRatio.objects.filter(
                customer_name=validated_data['customer_name'],
                is_default=True
            ).update(is_default=False)

        return super().create(validated_data)

    def update(self, instance, validated_data):
        """
        更新客户付款比例配置
        处理默认配置的互斥性
        """
        # 处理默认配置设置
        if validated_data.get('is_default', False) and not instance.is_default:
            CustomerPaymentRatio.objects.filter(
                customer_name=instance.customer_name,
                is_default=True
            ).exclude(id=instance.id).update(is_default=False)

        return super().update(instance, validated_data)

    def to_representation(self, instance):
        """
        自定义输出格式
        """
        data = super().to_representation(instance)

        # 添加附加信息
        data['validation_status'] = 'valid' if self.get_total_ratio(instance) == 100 else 'invalid'
        data['last_used'] = None  # 可以添加最后使用时间逻辑

        # 格式化日期
        if data.get('created_at'):
            data['created_at_formatted'] = instance.created_at.strftime('%Y-%m-%d %H:%M:%S')
        if data.get('updated_at'):
            data['updated_at_formatted'] = instance.updated_at.strftime('%Y-%m-%d %H:%M:%S')

        return data


class ContractSettlementSerializer(serializers.ModelSerializer):
    """
    合同终止结算序列化器
    包含结算信息以及关联的合同和操作人信息
    """
    contract_no = serializers.CharField(source='contract', read_only=True)  # 关联合同编号，只读
    customer_name = serializers.SerializerMethodField()  # 客户名称，通过方法获取
    operator_name = serializers.CharField(source='operator', read_only=True)  # 操作人用户名，只读
    
    class Meta:
        model = ContractSettlement
        fields = '__all__'
        read_only_fields = ['settlement_no', 'created_at', 'updated_at']
    
    def get_customer_name(self, obj):
        """
        获取客户名称
        通过合同编号查找对应的合同信息
        """
        if obj.contract:
            try:
                from apps.finance_app.models import SalesContract
                contract = SalesContract.objects.get(contract_no=obj.contract)
                return contract.contract_name
            except SalesContract.DoesNotExist:
                return "未知客户"
        return "未知客户"
    
    def validate(self, data):
        """
        验证结算数据
        确保结算金额计算正确
        """
        # 验证结算金额是否等于预收总额减去应收总额（与前端计算逻辑保持一致）
        if 'total_prepaid' in data and 'settlement_amount' in data and 'contract' in data:
            # 动态计算真实的应收总额（与to_representation方法保持一致）
            contract_no = data['contract']  # contract字段存储的是合同编号字符串
            from apps.finance_app.models import WriteOff
            from django.db.models import Sum
            
            # 查询该合同相关的核销记录中的应收账款总额
            real_receivable = WriteOff.objects.filter(
                contract_no=contract_no,
                has_receivable=True
            ).aggregate(total=Sum('receivable_amount'))['total'] or 0
            
            # 修正计算方向：结算金额 = 预收总额 - 应收总额（与前端保持一致）
            calculated_amount = data['total_prepaid'] - real_receivable
            if abs(data['settlement_amount'] - calculated_amount) > 0.01:  # 允许0.01的浮点数误差
                raise ValidationError(f"结算金额必须等于预收总额减去应收总额。预收总额：{data['total_prepaid']}，应收总额：{real_receivable}，计算结果：{calculated_amount}，传入值：{data['settlement_amount']}")
        
        return data
    
    def create(self, validated_data):
        """
        创建合同终止结算记录
        在创建时动态计算并更新应收总额
        """
        # 动态计算真实的应收总额
        if 'contract' in validated_data:
            contract_no = validated_data['contract']  # contract字段存储的是合同编号字符串
            from apps.finance_app.models import WriteOff
            from django.db.models import Sum
            
            # 查询该合同相关的核销记录中的应收账款总额
            real_receivable = WriteOff.objects.filter(
                contract_no=contract_no,
                has_receivable=True
            ).aggregate(total=Sum('receivable_amount'))['total'] or 0
            
            # 更新验证数据中的应收总额为动态计算的值
            validated_data['total_receivable'] = real_receivable
        
        return super().create(validated_data)

    def to_representation(self, instance):
        """
        自定义输出格式
        动态计算应收总额，确保显示正确的应收金额
        """
        data = super().to_representation(instance)
        
        # 动态计算应收总额（从核销记录中获取真实数据）
        if instance.contract:
            from apps.finance_app.models import WriteOff
            from django.db.models import Sum
            
            # 查询该合同相关的核销记录中的应收账款总额
            real_receivable = WriteOff.objects.filter(
                contract_no=instance.contract,
                has_receivable=True
            ).aggregate(total=Sum('receivable_amount'))['total'] or 0
            
            # 用动态计算的值覆盖数据库中的静态值
            data['total_receivable'] = str(real_receivable)
        
        # 格式化日期
        if data.get('settlement_date'):
            data['settlement_date_formatted'] = instance.settlement_date.strftime('%Y-%m-%d')
        if data.get('created_at'):
            data['created_at_formatted'] = instance.created_at.strftime('%Y-%m-%d %H:%M:%S')
        
        # 添加结算类型和状态的文本描述
        settlement_type_map = {
            'refund': '退款',
            'supplement': '补款',
            'balanced': '平衡'
        }
        settlement_status_map = {
            'pending': '待处理',
            'processing': '处理中',
            'completed': '已完成',
            'cancelled': '已取消'
        }
        
        data['settlement_type_text'] = settlement_type_map.get(instance.settlement_type, '')
        data['settlement_status_text'] = settlement_status_map.get(instance.status, '')
        
        return data


class ContractAmendmentSerializer(serializers.ModelSerializer):
    """
    合同变更序列化器
    用于合同变更记录的序列化和反序列化
    """
    approver_name = serializers.CharField(source='approver.username', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    
    # amount_difference 字段设置为只读，由模型的 save() 方法自动计算
    amount_difference = serializers.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        read_only=True,
        required=False
    )
    
    # 计算字段
    amount_difference_abs = serializers.SerializerMethodField()
    amendment_type_text = serializers.SerializerMethodField()
    status_text = serializers.SerializerMethodField()
    writeoff_status_text = serializers.SerializerMethodField()
    
    def get_amount_difference_abs(self, obj):
        """获取金额差异的绝对值"""
        return abs(obj.amount_difference) if obj.amount_difference else 0
    
    def get_amendment_type_text(self, obj):
        """获取变更类型的文本描述"""
        type_map = {
            'amount_increase': '合同金额增加',
            'amount_decrease': '合同金额减少',
            'terms_change': '条款变更'
        }
        return type_map.get(obj.amendment_type, '')
    
    def get_status_text(self, obj):
        """获取状态的文本描述"""
        status_map = {
            'draft': '草稿',
            'pending': '待审批',
            'approved': '已审批',
            'effective': '已生效',
            'cancelled': '已取消'
        }
        return status_map.get(obj.status, '')
    
    def get_writeoff_status_text(self, obj):
        """获取核销状态的文本描述"""
        if obj.writeoff_processed:
            return '已核销'
        elif obj.status == 'approved':
            return '待核销'
        else:
            return '不可核销'
    
    class Meta:
        model = ContractAmendment
        fields = [
            'id', 'amendment_no', 'contract_no', 'amended_contract_no', 'contract_name', 'amendment_date',
            'amendment_type', 'original_amount', 'amended_amount', 'amount_difference',
            'change_reason', 'change_description', 'status', 'approver', 'approval_date',
            'approval_comment', 'writeoff_processed', 'created_by', 'created_at', 'updated_at',
            'approver_name', 'created_by_name', 'amount_difference_abs', 'amendment_type_text',
            'status_text', 'writeoff_status_text'
        ]


class PrepaymentWriteOffSerializer(serializers.ModelSerializer):
    """
    预付款核销序列化器
    用于预付款核销记录的序列化和反序列化
    """
    contract_no = serializers.CharField(source='contract', read_only=True)
    contract_name = serializers.CharField(source='contract_amendment.contract_name', read_only=True)
    amendment_no = serializers.CharField(source='contract_amendment.amendment_no', read_only=True)
    operator_name = serializers.CharField(source='operator.username', read_only=True)
    
    # 添加完整的contract_amendment序列化（创建时可写，读取时只读）
    contract_amendment = serializers.PrimaryKeyRelatedField(
        queryset=ContractAmendment.objects.all(),
        required=False,
        allow_null=True
    )
    
    # 计算字段
    writeoff_type_text = serializers.SerializerMethodField()
    status_text = serializers.SerializerMethodField()

    batch_verified_total = serializers.SerializerMethodField()
    batch_payable_amount = serializers.SerializerMethodField()
    contract_remaining_receivable = serializers.SerializerMethodField()
    
    # 批次关联字段（只读，用于显示）
    delivery_batch_no = serializers.CharField(source='delivery.batch_no', read_only=True, allow_null=True)
    delivery_amount = serializers.DecimalField(source='delivery.amount', max_digits=12, decimal_places=2, read_only=True, allow_null=True)
    delivery_date = serializers.DateTimeField(source='delivery.delivery_date', read_only=True, allow_null=True)
    
    # 这些字段由后端自动生成/设置，不需要前端提供
    writeoff_no = serializers.CharField(read_only=True, required=False)
    # operator 字段由前端传递当前登录用户ID
    operator = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        required=True
    )
    priority_order = serializers.IntegerField(read_only=True, required=False)
    # 批次关联字段（可选，创建时可写）
    delivery = serializers.PrimaryKeyRelatedField(
        queryset=SalesDelivery.objects.all(),
        required=False,
        allow_null=True
    )
    
    def get_writeoff_type_text(self, obj):
        """获取核销类型的文本描述"""
        type_map = {
            'excess_writeoff': '超额核销',
            'normal_writeoff': '正常核销'
        }
        return type_map.get(obj.writeoff_type, '')
    
    def get_status_text(self, obj):
        """获取状态的文本描述"""
        status_map = {
            'pending': '待核销',
            'processing': '核销中',
            'completed': '已完成',
            'cancelled': '已取消'
        }
        return status_map.get(obj.status, '')

    def _get_batch_summary(self, obj):
        """
        获取批次汇总信息（按 contract + batch_no 聚合）
        返回：批次货值、批次已完成核销合计、客户应付金额
        """
        cache = self.context.setdefault('_batch_summary_cache', {})
        contract_no = getattr(obj, 'contract', None)
        batch_no = getattr(obj, 'batch_no', None)
        cache_key = f"{contract_no}__{batch_no}"

        if cache_key in cache:
            return cache[cache_key]

        if not contract_no or not batch_no:
            summary = {
                'batch_amount': Decimal('0.00'),
                'verified_total': Decimal('0.00'),
                'payable_amount': Decimal('0.00'),
            }
            cache[cache_key] = summary
            return summary

        batch_amount = Decimal('0.00')
        delivery_amount = None
        if getattr(obj, 'delivery', None) and getattr(obj.delivery, 'amount', None) is not None:
            delivery_amount = obj.delivery.amount
        else:
            delivery_amount = SalesDelivery.objects.filter(
                contract_no=contract_no,
                batch_no=batch_no
            ).order_by('-id').values_list('amount', flat=True).first()

        if delivery_amount is not None:
            try:
                batch_amount = Decimal(str(delivery_amount))
            except Exception:
                batch_amount = Decimal('0.00')

        verified_total = PrepaymentWriteOff.objects.filter(
            contract=contract_no,
            batch_no=batch_no,
            status='completed'
        ).aggregate(total=Sum('writeoff_amount'))['total'] or Decimal('0.00')

        batch_amount = batch_amount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        verified_total = Decimal(str(verified_total)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        payable_amount = (batch_amount - verified_total).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        if payable_amount < 0:
            payable_amount = Decimal('0.00')

        summary = {
            'batch_amount': batch_amount,
            'verified_total': verified_total,
            'payable_amount': payable_amount,
        }
        cache[cache_key] = summary
        return summary

    def get_batch_verified_total(self, obj):
        """
        获取本批次合计核销金额（仅统计已完成记录）
        """
        return self._get_batch_summary(obj)['verified_total']

    def get_batch_payable_amount(self, obj):
        """
        获取本批次客户应付金额（批次货值 - 本批次合计核销）
        """
        return self._get_batch_summary(obj)['payable_amount']

    def get_contract_remaining_receivable(self, obj):
        """
        获取合同当前剩余未核销应收金额（合同总额 - 已确认核销明细合计）。
        """
        cache = self.context.setdefault('_contract_remaining_receivable_cache', {})
        contract_no = getattr(obj, 'contract', None)
        if not contract_no or str(contract_no) in ('0', '无合同'):
            return Decimal('0.00')

        contract_no = str(contract_no).strip()
        if contract_no in cache:
            return cache[contract_no]

        contract_total = Decimal('0.00')
        contract = SalesContract.objects.filter(contract_no=contract_no).first()
        if contract and contract.total_amount is not None:
            try:
                contract_total = Decimal(str(contract.total_amount))
            except Exception:
                contract_total = Decimal('0.00')

        reversed_original_ids = WriteOff.objects.filter(
            original_writeoff__isnull=False,
            type='reverse',
            status='confirmed'
        ).values_list('original_writeoff_id', flat=True)

        verified_total = WriteOffItem.objects.filter(
            Q(contract__contract_no=contract_no) | Q(writeoff__contract_no=contract_no),
            writeoff__status='confirmed',
            writeoff__type='writeoff',
            is_receivable=False
        ).exclude(
            writeoff_id__in=reversed_original_ids
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0.00')

        try:
            verified_total = Decimal(str(verified_total))
        except Exception:
            verified_total = Decimal('0.00')

        remaining = contract_total - verified_total
        if remaining < 0:
            remaining = Decimal('0.00')

        remaining = remaining.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        cache[contract_no] = remaining
        return remaining
    
    class Meta:
        model = PrepaymentWriteOff
        fields = '__all__'


class SupplementaryPaymentSerializer(serializers.ModelSerializer):
    """
    补交记录序列化器
    用于补交记录的序列化和反序列化
    """
    # 关联字段
    contract_no = serializers.CharField(source='contract', read_only=True)
    contract_name = serializers.SerializerMethodField()
    amendment_no = serializers.CharField(source='contract_amendment.amendment_no', read_only=True)
    operator_name = serializers.CharField(source='operator.username', read_only=True)
    
    # 字段映射 - 为了兼容前端期望的字段名
    amount = serializers.DecimalField(source='required_amount', max_digits=12, decimal_places=2)
    payment_date = serializers.DateField(source='due_date')  # 计划补交日期映射到due_date
    actual_payment_date = serializers.DateField(source='payment_date', required=False, allow_null=True)  # 实际补交日期映射到payment_date
    
    # 计算字段
    payment_type_text = serializers.SerializerMethodField()
    status_text = serializers.SerializerMethodField()
    payment_method_text = serializers.SerializerMethodField()
    
    def get_contract_name(self, obj):
        """获取合同名称"""
        # 由于contract字段是CharField，我们需要通过其他方式获取合同名称
        # 这里可以根据实际业务逻辑调整
        if hasattr(obj, 'contract_amendment') and obj.contract_amendment:
            return getattr(obj.contract_amendment, 'contract_name', '')
        return ''
    
    def get_payment_type_text(self, obj):
        """获取补交类型的文本描述"""
        type_map = {
            'prepayment': '预付款',
            'goods_payment': '货款',
            'acceptance_payment': '验收款',
            'warranty_deposit': '质保金',
            'separate': '单独补交'
        }
        return type_map.get(obj.payment_type, '')
    
    def get_status_text(self, obj):
        """获取状态的文本描述"""
        status_map = {
            'pending': '待补交',
            'processing': '补交中',
            'completed': '已完成',
            'cancelled': '已取消'
        }
        return status_map.get(obj.status, '')
    
    def get_payment_method_text(self, obj):
        """获取支付方式的文本描述"""
        method_map = {
            'separate': '单独补交',
            'with_goods': '随货款补交',
            'bank_transfer': '银行转账',
            'cash': '现金',
            'check': '支票',
            'other': '其他'
        }
        return method_map.get(obj.payment_method, '')
    
    class Meta:
        model = SupplementaryPayment
        fields = [
            'id', 'payment_no', 'contract', 'contract_no', 'contract_name', 
            'contract_amendment', 'amendment_no', 'payment_type', 'payment_type_text',
            'amount', 'required_amount', 'paid_amount', 'remaining_amount',
            'payment_method', 'payment_method_text', 'payment_date', 'due_date',
            'actual_payment_date', 'status', 'status_text', 'operator', 'operator_name',
            'remark', 'created_at', 'updated_at'
        ]
