from django.db import models
# from django.contrib.auth.models import User
from apps.users.models import User
import datetime
from datetime import date
from decimal import Decimal
from django.core.validators import MinValueValidator, MaxValueValidator


class Customer(models.Model):
    """
    客户信息模型
    用于存储客户的基本信息，包括名称、编码、联系方式等
    """
    name = models.CharField(max_length=100, verbose_name="客户名称")  # 客户名称，不能为空
    code = models.CharField(max_length=50, unique=True, verbose_name="客户编码")  # 客户唯一编码
    contact = models.CharField(max_length=50, blank=True, verbose_name="联系人")  # 联系人姓名，可为空
    phone = models.CharField(max_length=20, blank=True, verbose_name="联系电话")  # 联系电话，可为空
    address = models.TextField(blank=True, verbose_name="地址")  # 客户地址，可为空
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")  # 记录创建时间
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")  # 记录最后更新时间

    class Meta:
        verbose_name = "客户"
        verbose_name_plural = verbose_name
        db_table = 'ar_ap_customer'

    def __str__(self):
        return self.name


class SalesContract(models.Model):
    """
    销售合同模型
    用于管理销售合同信息，包括合同编号、客户、金额、状态等
    """
    STATUS_CHOICES = (
        ('0', '执行中'),  # 合同已生效
        ('1', '终止'),  # 合同已终止
        ('2', '完成'),  # 合同已完成
    )
    
    WRITEOFF_STATUS_CHOICES = (
        ('pending', '核销中'),  # 核销进行中
        ('completed', '已完成'),  # 核销已完成
    )

    contract_no = models.CharField(max_length=50, unique=True, verbose_name="合同编号")  # 合同唯一编号
    contract_name = models.CharField(max_length=255, verbose_name="客户名称")  # 关联客户，不允许删除
    sign_date = models.DateField(verbose_name="签订日期")  # 合同签订日期
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="总金额")  # 合同总金额
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='0', verbose_name="状态")  # 合同状态
    writeoff_status = models.CharField(max_length=20, choices=WRITEOFF_STATUS_CHOICES, default='pending', verbose_name="核销已完成")  # 核销完成状态
    payment_terms = models.JSONField(verbose_name="付款条款")  # 付款条款，JSON格式存储
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "销售合同"
        verbose_name_plural = verbose_name
        db_table = 'ar_ap_salescontract'

    def __str__(self):
        return self.contract_no


class SalesOrder(models.Model):
    """
    销售订单模型
    用于管理销售订单信息，关联销售合同
    """
    STATUS_CHOICES = (
        ('pending', '待处理'),  # 订单待处理
        ('processing', '处理中'),  # 订单处理中
        ('completed', '已完成'),  # 订单已完成
        ('cancelled', '已取消'),  # 订单已取消
    )

    order_no = models.CharField(max_length=50, unique=True, verbose_name="订单编号")  # 订单唯一编号
    contract = models.ForeignKey(SalesContract, on_delete=models.PROTECT, verbose_name="关联合同")  # 关联销售合同
    order_date = models.DateField(verbose_name="订单日期")  # 订单日期
    order_amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="订单金额")  # 订单金额
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="状态")  # 订单状态
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "销售订单"
        verbose_name_plural = verbose_name
        db_table = 'ar_ap_salesorder'

    def __str__(self):
        return self.order_no


class SalesDelivery(models.Model):
    """
    销售发货模型
    用于管理销售发货信息，关联销售订单
    """
    STATUS_CHOICES = (
        ('pending', '待发货'),  # 待发货状态
        ('shipped', '已发货'),  # 已发货状态
        ('received', '已收货'),  # 客户已收货
        ('returned', '已退货'),  # 客户已退货
    )

    contract_no = models.CharField(max_length=50, verbose_name="合同号")  # 合同唯一编号
    delivery_date = models.DateTimeField(verbose_name="发货日期")  # 发货日期
    batch_no = models.CharField(max_length=50, verbose_name="发货批次")  # 发货批次号
    quantity = models.IntegerField(verbose_name="发货数量")  # 发货数量
    amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="发货金额")  # 发货金额
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='shipped', verbose_name="状态")  # 发货状态
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")
    login_id = models.IntegerField(verbose_name="用户id")
    headzj = models.CharField(max_length=20, verbose_name="表头主键")
    bobyzj = models.CharField(max_length=20, verbose_name="表体主键")
    writeoff_id = models.BigIntegerField(verbose_name="核销记录表id")
    is_state = models.CharField(max_length=1, verbose_name='判断是否在核销页面显示')  # 用于反核销标识

    class Meta:
        verbose_name = "销售发货"
        verbose_name_plural = verbose_name
        db_table = 'ar_ap_salesdelivery'

    def __str__(self):
        return f"{self.contract_no} - {self.batch_no}"


class Payment(models.Model):
    """
    销售到款模型
    用于管理客户付款信息，支持多种付款类型
    """
    TYPE_CHOICES = (
        ('prepayment', '预付款'),  # 预付款类型
        ('material', '备料款'),  # 备料款类型
        ('arrival', '到货款'),  # 到货款类型（合并原发货款功能）
        ('acceptance', '验收款'),  # 验收款类型
        ('warranty', '质保款'),  # 质保款类型
    )

    STATUS_CHOICES = (
        ('pending', '待核销'),  # 待核销状态
        ('partial', '部分核销'),  # 部分核销状态
        ('completed', '已核销'),  # 已完全核销
        ('cancelled', '已取消'),  # 已取消状态
    )

    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, null=True, blank=True,
                                 verbose_name="客户")  # 关联客户，允许为空
    payment_date = models.DateField(verbose_name="收款日期", default=datetime.date.today)  # 收款日期，默认为今天
    amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00, verbose_name="收款金额")  # 收款金额
    type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='prepayment',
                            verbose_name="收款类型")  # 收款类型，默认为预付款
    type2 = models.CharField(max_length=20, choices=TYPE_CHOICES, default='', verbose_name="收款类型")  # 收款类型，默认为预付款
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="状态")  # 收款状态
    contract = models.ForeignKey(SalesContract, on_delete=models.PROTECT, null=True, blank=True,
                                 verbose_name="关联合同")  # 可选关联合同
    order = models.ForeignKey(SalesOrder, on_delete=models.PROTECT, null=True, blank=True,
                              verbose_name="关联订单")  # 可选关联订单
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "销售到款"
        verbose_name_plural = verbose_name
        db_table = 'ar_ap_payment'
        ordering = ['-created_at']  # 默认按创建时间倒序

    def __str__(self):
        return f"Payment {self.id} - {self.amount}"


class WriteOff(models.Model):
    """
    核销记录模型
    用于管理收款核销记录，包括核销和反核销
    """
    TYPE_CHOICES = (
        ('writeoff', '核销'),  # 核销类型
        ('reverse', '反核销'),  # 反核销类型
    )

    STATUS_CHOICES = (
        ('draft', '草稿'),  # 草稿状态
        ('confirmed', '已确认'),  # 已确认状态
        ('cancelled', '已取消'),  # 已取消状态
    )

    writeoff_no = models.CharField(max_length=50, unique=True, verbose_name="核销单号")  # 核销单唯一编号
    writeoff_date = models.DateField(verbose_name="核销日期")  # 核销日期
    operator = models.ForeignKey(User, on_delete=models.PROTECT, verbose_name="核销人")  # 执行核销的用户
    type = models.CharField(max_length=20, choices=TYPE_CHOICES, verbose_name="核销类型")  # 核销类型
    original_writeoff = models.ForeignKey('self', on_delete=models.PROTECT, null=True, blank=True,
                                          verbose_name="原核销记录")  # 反核销时关联的原始核销记录
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft', verbose_name="状态")  # 核销状态
    amount = models.DecimalField(max_digits=18, decimal_places=2, default=0, verbose_name="核销金额")
    contract_no = models.CharField(default=0, max_length=20, verbose_name="合同编号")
    customer_name = models.CharField(max_length=255, verbose_name="客户名称")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")
    payment_id = models.BigIntegerField(verbose_name="到款id")
    remark = models.CharField(max_length=255, verbose_name="备注")

    # 应收账款汇总信息
    has_receivable = models.BooleanField(default=False, verbose_name="是否有应收账款")
    total_batch_value = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="批次货值总额")
    total_verified_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0,
                                                verbose_name="已核销金额总额")
    receivable_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="应收账款金额")
    receivable_percentage = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="应收账款比例")
    # 新增：到期日期（账期），用于前端设置账期
    due_date = models.DateField(null=True, blank=True, verbose_name="到期日期")

    class Meta:
        verbose_name = "核销记录"
        verbose_name_plural = verbose_name
        db_table = 'ar_ap_writeoff'

    def __str__(self):
        return f"WriteOff {self.id} - {self.writeoff_no}"


class WriteOffItem(models.Model):
    """
    核销明细模型
    用于记录具体的核销明细信息，关联核销记录和收款记录
    """
    TYPE_CHOICES = (
        ('prepayment', '预付款'),  # 预付款类型
        ('material', '备料款'),  # 备料款类型
        ('arrival', '到货款'),  # 到货款类型（合并原发货款功能）
        ('acceptance', '验收款'),  # 验收款类型
        ('warranty', '质保款'),  # 质保款类型
        ('receivable', '应收账款'),  # 应收账款类型（新增）
    )

    writeoff = models.ForeignKey(WriteOff, on_delete=models.CASCADE, related_name='items',
                                 verbose_name="核销记录")  # 关联的核销记录
    payment = models.ForeignKey(Payment, on_delete=models.PROTECT, verbose_name="关联到款")  # 关联的收款记录
    contract = models.ForeignKey(SalesContract, on_delete=models.PROTECT, null=True, blank=True,
                                 verbose_name="关联合同")  # 可选关联合同
    order = models.ForeignKey(SalesOrder, on_delete=models.PROTECT, null=True, blank=True,
                              verbose_name="关联订单")  # 可选关联订单
    delivery = models.ForeignKey(SalesDelivery, on_delete=models.PROTECT, null=True, blank=True,
                                 verbose_name="关联发货")  # 可选关联发货单
    amount = models.DecimalField(max_digits=18, decimal_places=2, verbose_name="核销金额")  # 核销金额
    writeoff_type = models.CharField(max_length=20, choices=TYPE_CHOICES, verbose_name="核销类型")  # 核销类型
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    # 批次核销相关字段
    is_batch_related = models.BooleanField(default=False, verbose_name="是否批次相关核销")
    batch_verification_type = models.CharField(max_length=30, blank=True, null=True, verbose_name="批次核销类型")
    ratio_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name="核销比例")
    description = models.TextField(blank=True, null=True, verbose_name="核销说明")

    # 应收账款相关字段
    is_receivable = models.BooleanField(default=False, verbose_name="是否为应收账款记录")
    batch_value = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="批次货值")
    receivable_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name="应收比例")
    remaining_prepayment = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, verbose_name="剩余预付款")
    remaining_material = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, verbose_name="剩余备料款")

    class Meta:
        verbose_name = "核销明细"
        verbose_name_plural = verbose_name
        db_table = 'ar_ap_writeoffitem'

    def __str__(self):
        return f"WriteOffItem {self.id} - {self.writeoff.writeoff_no} - {self.amount}"


class CustomerPaymentRatio(models.Model):
    """
    客户付款比例配置模型
    用于管理客户的付款比例配置，包括预付款、备料款、到货款、验收款、质保款等比例
    """

    customer_name = models.CharField(max_length=200, verbose_name='客户名称')
    contract_no = models.CharField(max_length=100, blank=True, null=True, verbose_name='合同编号')
    prepayment_ratio = models.DecimalField(
        max_digits=5, decimal_places=2, default=Decimal('10.00'),
        validators=[MinValueValidator(Decimal('0.00')), MaxValueValidator(Decimal('100.00'))],
        verbose_name='预收款比例(%)'
    )
    material_ratio = models.DecimalField(
        max_digits=5, decimal_places=2, default=Decimal('20.00'),
        validators=[MinValueValidator(Decimal('0.00')), MaxValueValidator(Decimal('100.00'))],
        verbose_name='备料款比例(%)'
    )
    arrival_ratio = models.DecimalField(
        max_digits=5, decimal_places=2, default=Decimal('30.00'),
        validators=[MinValueValidator(Decimal('0.00')), MaxValueValidator(Decimal('100.00'))],
        verbose_name='到货款比例(%)'
    )
    acceptance_ratio = models.DecimalField(
        max_digits=5, decimal_places=2, default=Decimal('30.00'),
        validators=[MinValueValidator(Decimal('0.00')), MaxValueValidator(Decimal('100.00'))],
        verbose_name='验收款比例(%)'
    )
    warranty_ratio = models.DecimalField(
        max_digits=5, decimal_places=2, default=Decimal('10.00'),
        validators=[MinValueValidator(Decimal('0.00')), MaxValueValidator(Decimal('100.00'))],
        verbose_name='质保款比例(%)'
    )
    is_active = models.BooleanField(default=True, verbose_name='是否激活')
    is_default = models.BooleanField(default=False, verbose_name='是否为默认配置')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    created_by = models.CharField(max_length=100, blank=True, null=True, verbose_name='创建人')
    updated_by = models.CharField(max_length=100, blank=True, null=True, verbose_name='更新人')
    remark = models.TextField(blank=True, null=True, verbose_name='备注')

    class Meta:
        verbose_name = '客户付款比例配置'
        verbose_name_plural = '客户付款比例配置'
        db_table = 'ar_ap_finance_customer_payment_ratio'
        unique_together = ('customer_name', 'contract_no')
        indexes = [
            models.Index(fields=['customer_name', 'is_active']),
            models.Index(fields=['is_default', 'is_active']),
        ]

    def __str__(self):
        return f"{self.customer_name} - {self.contract_no or '默认配置'}"


class ContractSettlement(models.Model):
    """
    合同终止结算模型
    用于管理合同终止时的预付款一次性结算
    比较合同下的应收和预收，多退少补
    """
    SETTLEMENT_TYPE_CHOICES = (
        ('refund', '退款'),  # 预收大于应收，需要退款
        ('supplement', '补款'),  # 预收小于应收，需要补款
        ('balanced', '平衡'),  # 预收等于应收，无需退补
    )
    
    STATUS_CHOICES = (
        ('pending', '待结算'),  # 待结算状态
        ('processing', '结算中'),  # 结算处理中
        ('completed', '已完成'),  # 结算已完成
        ('cancelled', '已取消'),  # 结算已取消
    )
    
    settlement_no = models.CharField(max_length=50, unique=True, blank=True, verbose_name="结算单号")  # 结算单唯一编号
    settlement_date = models.DateField(verbose_name="结算日期")  # 结算日期
    operator = models.CharField(max_length=100, verbose_name="操作人")  # 执行结算的操作人
    contract = models.CharField(max_length=50, null=True, blank=True, verbose_name="关联合同编号")  # 关联的合同编号（可选）
    total_receivable = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="应收总额")  # 应收总额
    total_prepaid = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="预收总额")  # 预收总额
    settlement_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="结算金额")  # 结算金额
    settlement_type = models.CharField(max_length=20, choices=SETTLEMENT_TYPE_CHOICES, verbose_name="结算类型")  # 结算类型
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="结算状态")  # 结算状态
    remark = models.TextField(blank=True, null=True, verbose_name="备注")  # 备注信息
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")  # 创建时间
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")  # 更新时间
    
    class Meta:
        verbose_name = "合同终止结算"
        verbose_name_plural = verbose_name
        db_table = 'ar_ap_contract_settlement'
    
    def save(self, *args, **kwargs):
        """重写save方法，自动生成结算单号"""
        if not self.settlement_no:
            import uuid
            self.settlement_no = f"JS{datetime.datetime.now().strftime('%Y%m%d')}{str(uuid.uuid4().int)[:6]}"
        super().save(*args, **kwargs)
    
    def get_settlement_type_display_text(self):
        """
        获取结算类型的中文显示文本
        """
        type_dict = dict(self.SETTLEMENT_TYPE_CHOICES)
        return type_dict.get(self.settlement_type, self.settlement_type)
    
    @property
    def settlement_type_text(self):
        """
        结算类型文本属性，用于向后兼容
        """
        return self.get_settlement_type_display_text()
    
    def __str__(self):
        return f"{self.settlement_no} - {self.contract.contract_no}"


class ContractAmendment(models.Model):
    """
    合同补充协议模型
    用于管理合同变更信息，包括金额变更、条款变更等
    """
    AMENDMENT_TYPE_CHOICES = (
        ('amount_increase', '金额增加'),  # 合同金额增加
        ('amount_decrease', '金额减少'),  # 合同金额减少
        ('terms_change', '条款变更'),  # 合同条款变更
        ('content_change', '内容变更'),  # 合同内容变更
    )
    
    STATUS_CHOICES = (
        ('draft', '草稿'),  # 草稿状态
        ('pending', '待审批'),  # 待审批状态
        ('approved', '已审批'),  # 已审批状态
        ('effective', '已生效'),  # 已生效状态
        ('cancelled', '已取消'),  # 已取消状态
    )
    
    amendment_no = models.CharField(max_length=50, unique=True, verbose_name="补充协议编号")  # 补充协议唯一编号
    amendment_date = models.DateField(verbose_name="签订日期")  # 补充协议签订日期
    amendment_type = models.CharField(max_length=20, choices=AMENDMENT_TYPE_CHOICES, verbose_name="变更类型")  # 变更类型
    contract_no = models.CharField(max_length=50, verbose_name="原合同编号", default="")  # 原合同编号
    amended_contract_no = models.CharField(max_length=50, null=True, blank=True, verbose_name="补充协议合同号", default="")  # 补充协议签订后的新合同号（发货时使用的合同号）
    contract_name = models.CharField(max_length=255, verbose_name="合同名称", default="")  # 合同名称
    original_amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="原合同金额")  # 原合同金额
    amended_amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="变更后金额")  # 变更后金额
    amount_difference = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="金额差额")  # 金额差额
    original_prepayment_ratio = models.DecimalField(max_digits=5, decimal_places=2, default=10.00, verbose_name="原预付款比例(%)")  # 原预付款比例
    amended_prepayment_ratio = models.DecimalField(max_digits=5, decimal_places=2, default=10.00, verbose_name="变更后预付款比例(%)")  # 变更后预付款比例
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft', verbose_name="状态")  # 补充协议状态
    effective_date = models.DateField(null=True, blank=True, verbose_name="生效日期")  # 生效日期
    change_reason = models.TextField(verbose_name="变更原因")  # 变更原因
    change_description = models.TextField(null=True, blank=True, verbose_name="变更详细说明")  # 变更详细说明
    created_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name='created_amendments', verbose_name="创建人")  # 创建人
    approver = models.ForeignKey(User, on_delete=models.PROTECT, null=True, blank=True, verbose_name="审批人")  # 审批人
    approval_date = models.DateTimeField(null=True, blank=True, verbose_name="审批时间")  # 审批时间
    approval_comment = models.TextField(null=True, blank=True, verbose_name="审批意见")  # 审批意见
    
    # 核销相关字段
    writeoff_processed = models.BooleanField(default=False, verbose_name="是否已处理核销")  # 是否已处理核销
    writeoff_date = models.DateField(null=True, blank=True, verbose_name="核销处理日期")  # 核销处理日期
    writeoff_notes = models.TextField(null=True, blank=True, verbose_name="核销处理备注")  # 核销处理备注
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")  # 创建时间
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")  # 更新时间
    
    class Meta:
        verbose_name = "合同补充协议"
        verbose_name_plural = verbose_name
        db_table = 'ar_ap_contract_amendment'
        ordering = ['-created_at']
    
    def save(self, *args, **kwargs):
        """重写save方法，自动计算金额差额"""
        # 对于内容变更和条款变更，金额可能为0，需要特殊处理
        if self.amendment_type in ['content_change', 'terms_change']:
            # 内容变更和条款变更不涉及金额变化，金额差额为0
            if self.original_amount is None:
                self.original_amount = Decimal('0.00')
            if self.amended_amount is None:
                self.amended_amount = Decimal('0.00')
            self.amount_difference = Decimal('0.00')
        elif self.original_amount is not None and self.amended_amount is not None:
            # 金额变更类型，计算金额差额
            self.amount_difference = self.amended_amount - self.original_amount
        super().save(*args, **kwargs)
    
    def __str__(self):
        contract_info = self.amended_contract_no if self.amended_contract_no else self.contract_no
        return f"{self.amendment_no} - {contract_info}"


class PrepaymentWriteOff(models.Model):
    """
    预付款核销记录模型
    用于管理合同变更后的预付款核销记录
    """
    WRITEOFF_TYPE_CHOICES = (
        ('excess_writeoff', '超额核销'),  # 合同金额减少时的超额预付款核销
        ('normal_writeoff', '正常核销'),  # 正常的预付款核销
    )
    
    STATUS_CHOICES = (
        ('pending', '待核销'),  # 待核销状态
        ('processing', '核销中'),  # 核销处理中
        ('completed', '已完成'),  # 核销已完成
        ('cancelled', '已取消'),  # 核销已取消
    )
    
    PAYMENT_TYPE_CHOICES = (
        ('prepayment', '预付款'),  # 预付款
        ('material', '备料款'),  # 备料款
        ('arrival', '到货款'),  # 到货款
        ('acceptance', '验收款'),  # 验收款
        ('warranty', '质保金'),  # 质保金
    )
    
    writeoff_no = models.CharField(max_length=50, unique=True, verbose_name="核销单号")  # 核销单唯一编号
    writeoff_date = models.DateField(verbose_name="核销日期")  # 核销日期
    contract_amendment = models.ForeignKey(ContractAmendment, on_delete=models.PROTECT, verbose_name="关联补充协议")  # 关联的补充协议
    contract = models.CharField(max_length=50, null=True, blank=True, verbose_name="关联合同编号")  # 关联的合同编号（可选）
    writeoff_type = models.CharField(max_length=20, choices=WRITEOFF_TYPE_CHOICES, verbose_name="核销类型")  # 核销类型
    payment_type = models.CharField(max_length=20, choices=PAYMENT_TYPE_CHOICES, verbose_name="核销款项类型")  # 核销的款项类型
    total_excess_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, verbose_name="总超额金额")  # 总超额金额（仅超额核销时需要）
    writeoff_amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="本次核销金额")  # 本次核销金额
    remaining_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="剩余待核销金额")  # 剩余待核销金额
    priority_order = models.IntegerField(verbose_name="核销优先级")  # 核销优先级（1=货款，2=验收款，3=质保金）
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="状态")  # 核销状态
    operator = models.ForeignKey(User, on_delete=models.PROTECT, verbose_name="操作人")  # 执行核销的操作人
    remark = models.TextField(null=True, blank=True, verbose_name="备注")  # 备注信息
    # 批次关联字段
    batch_no = models.CharField(max_length=50, null=True, blank=True, verbose_name="关联发货批次号")  # 关联发货批次号（用于快速查询和显示）
    delivery = models.ForeignKey(SalesDelivery, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="关联发货记录")  # 关联发货记录（可选，用于详细关联）
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")  # 创建时间
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")  # 更新时间
    
    class Meta:
        verbose_name = "预付款核销记录"
        verbose_name_plural = verbose_name
        db_table = 'ar_ap_prepayment_writeoff'
        ordering = ['-created_at']
    
    def save(self, *args, **kwargs):
        """重写save方法，自动生成核销单号"""
        if not self.writeoff_no:
            import uuid
            self.writeoff_no = f"HX{datetime.datetime.now().strftime('%Y%m%d')}{str(uuid.uuid4().int)[:6]}"
        super().save(*args, **kwargs)
    
    def __str__(self):
        """
        返回预付款核销记录的字符串表示
        """
        contract_info = self.contract if self.contract else "无关联合同"
        return f"{self.writeoff_no} - {contract_info}"


class SupplementaryPayment(models.Model):
    """
    补交记录模型
    用于管理合同金额增加时的补交预付款记录
    """
    PAYMENT_STATUS_CHOICES = (
        ('pending', '待补交'),  # 待补交状态
        ('partial', '部分补交'),  # 部分补交状态
        ('completed', '已完成'),  # 补交已完成
        ('overdue', '已逾期'),  # 补交已逾期
    )
    
    PAYMENT_METHOD_CHOICES = (
        ('separate', '单独补交'),  # 单独补交预付款
        ('with_goods', '随货款补交'),  # 随下次货款一起补交
    )
    
    PAYMENT_TYPE_CHOICES = (
        ('prepayment', '预付款'),  # 预付款
        ('goods_payment', '货款'),  # 货款
        ('acceptance_payment', '验收款'),  # 验收款
        ('warranty_deposit', '质保金'),  # 质保金
    )
    
    payment_no = models.CharField(max_length=50, unique=True, verbose_name="补交单号", default="")  # 补交单唯一编号
    payment_date = models.DateField(null=True, blank=True, verbose_name="实际补交日期")  # 实际补交日期（确认补交时设置）
    payment_type = models.CharField(max_length=20, choices=PAYMENT_TYPE_CHOICES, default='prepayment', verbose_name="补交类型")  # 补交类型
    contract_amendment = models.ForeignKey(ContractAmendment, on_delete=models.PROTECT, verbose_name="关联补充协议")  # 关联的补充协议
    contract = models.CharField(max_length=50, null=True, blank=True, verbose_name="关联合同编号")  # 关联的合同编号（可选）
    required_amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="应补交金额")  # 应补交金额
    paid_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="已补交金额")  # 已补交金额
    remaining_amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="剩余应补交金额")  # 剩余应补交金额
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, verbose_name="补交方式")  # 补交方式
    due_date = models.DateField(verbose_name="应补交截止日期")  # 应补交截止日期
    status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending', verbose_name="状态")  # 补交状态
    operator = models.ForeignKey(User, on_delete=models.PROTECT, verbose_name="操作人")  # 执行操作的人员
    remark = models.TextField(null=True, blank=True, verbose_name="备注")  # 备注信息
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")  # 创建时间
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")  # 更新时间
    
    class Meta:
        verbose_name = "补交记录"
        verbose_name_plural = verbose_name
        db_table = 'ar_ap_supplementary_payment'
        ordering = ['-created_at']
    
    def save(self, *args, **kwargs):
        """重写save方法，自动生成补交单号和计算剩余金额"""
        if not self.payment_no:
            import uuid
            self.payment_no = f"BJ{datetime.datetime.now().strftime('%Y%m%d')}{str(uuid.uuid4().int)[:6]}"
        
        # 计算剩余应补交金额
        if self.required_amount and self.paid_amount is not None:
            self.remaining_amount = self.required_amount - self.paid_amount
        
        super().save(*args, **kwargs)
    
    def __str__(self):
        """
        返回补交记录的字符串表示
        """
        contract_info = self.contract if self.contract else "无关联合同"
        return f"{self.payment_no} - {contract_info}"
