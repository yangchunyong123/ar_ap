from django.contrib import admin

from django.contrib import admin
from .models import Customer, SalesContract, SalesOrder, SalesDelivery, Payment, WriteOff, WriteOffItem

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'contact', 'phone', 'created_at', 'updated_at')
    search_fields = ('name', 'code', 'contact', 'phone')
    list_filter = ('created_at', 'updated_at')

@admin.register(SalesContract)
class SalesContractAdmin(admin.ModelAdmin):
    list_display = ('contract_no', 'contract_name', 'sign_date', 'total_amount', 'status', 'created_at', 'updated_at')
    search_fields = ('contract_no', 'contract_name')
    list_filter = ('status', 'sign_date', 'created_at')

@admin.register(SalesOrder)
class SalesOrderAdmin(admin.ModelAdmin):
    list_display = ('order_no', 'contract', 'order_date', 'order_amount', 'status', 'created_at', 'updated_at')
    search_fields = ('order_no', 'contract__contract_no')
    list_filter = ('status', 'order_date', 'created_at')

@admin.register(SalesDelivery)
class SalesDeliveryAdmin(admin.ModelAdmin):
    list_display = ('contract_no', 'delivery_date', 'batch_no', 'quantity', 'amount', 'status', 'created_at', 'updated_at')
    search_fields = ('contract_no', 'batch_no')
    list_filter = ('status', 'delivery_date', 'created_at')

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('customer', 'payment_date', 'amount', 'type', 'status', 'contract', 'order', 'created_at', 'updated_at')
    search_fields = ('customer__name', 'contract__contract_no', 'order__order_no')
    list_filter = ('type', 'status', 'payment_date', 'created_at')

@admin.register(WriteOff)
class WriteOffAdmin(admin.ModelAdmin):
    list_display = ('writeoff_no', 'writeoff_date', 'operator', 'type', 'status', 'amount', 'contract_no', 'customer_name', 'payment_id', 'created_at', 'updated_at')
    search_fields = ('writeoff_no', 'contract_no', 'customer_name', 'operator__username')
    list_filter = ('type', 'status', 'writeoff_date', 'created_at')
    raw_id_fields = ('operator',)

@admin.register(WriteOffItem)
class WriteOffItemAdmin(admin.ModelAdmin):
    list_display = ('writeoff', 'payment', 'contract', 'order', 'delivery', 'amount', 'writeoff_type', 'is_batch_related', 'is_receivable', 'created_at', 'updated_at')
    search_fields = ('writeoff__writeoff_no', 'payment__id', 'contract__contract_no', 'order__order_no', 'delivery__batch_no')
    list_filter = ('writeoff_type', 'is_batch_related', 'is_receivable', 'created_at')
    raw_id_fields = ('writeoff', 'payment', 'contract', 'order', 'delivery')
