# -*- coding: UTF-8 -*-
from django.conf.urls.static import static
from django.conf import settings
from apps.finance_app import views
from django.urls import path, include
from rest_framework.routers import DefaultRouter

router = DefaultRouter()

# 注册视图集路由
router.register(r'users', views.UserViewSet)  # 用户管理接口
router.register(r'customers', views.CustomerViewSet)  # 客户管理接口
# router.register(r'contracts', views.SalesContractViewSet)  # 销售合同管理接口
router.register(r'orders', views.SalesOrderViewSet)  # 销售订单管理接口
# router.register(r'zsgcdeliveries', views.SalesDeliveryViewSet)  # 销售发货管理接口
router.register(r'payments', views.PaymentViewSet)  # 销售到款管理接口
router.register(r'verifications', views.WriteOffViewSet)  # 核销记录管理接口
router.register(r'verification-items', views.WriteOffItemViewSet)  # 核销明细管理接口
router.register(r'receivables', views.ReceivableViewSet, basename='receivable')  # 应收账款管理接口
router.register(r'customer-payment-ratios', views.CustomerPaymentRatioViewSet)  # 客户付款比例配置接口
router.register(r'contract-settlements', views.ContractSettlementViewSet)  # 合同终止结算管理接口
router.register(r'settlement-contracts', views.SalesContractViewSet)  # 可结算合同管理接口
router.register(r'contract-amendments', views.ContractAmendmentViewSet)  # 合同变更管理接口
router.register(r'prepayment-writeoffs', views.PrepaymentWriteOffViewSet)  # 预付款核销管理接口
router.register(r'supplementary-payments', views.SupplementaryPaymentViewSet)  # 补交记录管理接口
urlpatterns = [
    path('', include(router.urls)),
    path('contracts/', views.ContractListView.as_view(), name='contracts'),
    path('contracts/<str:contract_id>/', views.ContractDetailView.as_view(), name='contract-detail'),
    path('contracts/<str:contract_id>/deliveries/', views.DeliveryBatchListView.as_view(), name='delivery-batch-list'),
    path('contracts/<str:contract_id>/prepayment-deliveries/', views.PrepaymentDeliveryBatchView.as_view(), name='prepayment-delivery-batch-list'),
    path('zsgcdeliveries/', views.SalesDeliveryViewSet.as_view(), name='delivery-batch-list'),
    path('dashboard/stats/', views.DashboardStatsView.as_view(), name='dashboard-stats'),  # 仪表板统计接口
    path('contract-amendment-analysis/', views.contract_amendment_analysis, name='contract-amendment-analysis'),  # 合同变更分析接口
    path('prepayment-writeoff-analysis/', views.prepayment_writeoff_analysis, name='prepayment-writeoff-analysis'),  # 预付款核销分析接口
    path('process-contract-amendment/', views.process_contract_amendment, name='process-contract-amendment'),  # 处理合同变更接口
    path('validate-business-data/', views.validate_business_data, name='validate-business-data'),  # 业务数据验证接口

]
# 添加这行 允许所有的media文件被访问
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
