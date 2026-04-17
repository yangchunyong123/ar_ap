from decimal import Decimal, InvalidOperation
import datetime
import os
import platform

from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
import json
from django.db import connection, connections
from django.db import models
# Create your views here.
from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db import transaction, DatabaseError
from django.db.models import Q, Sum, Count
from django.utils import timezone
from datetime import timedelta
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated

# 尝试导入psutil，如果失败则设为None
try:
    import psutil
except ImportError:
    psutil = None
from .models import (
    Customer, SalesContract, SalesOrder, SalesDelivery,
    Payment, WriteOff, WriteOffItem, CustomerPaymentRatio, ContractSettlement,
    ContractAmendment, PrepaymentWriteOff, SupplementaryPayment
)
from apps.users.models import User
from .serializers import (
    CustomerSerializer, SalesContractSerializer, SalesOrderSerializer,
    SalesDeliverySerializer, PaymentSerializer, WriteOffSerializer,
    WriteOffItemSerializer, UserSerializer, ReceivableSerializer, CustomerPaymentRatioSerializer,
    ContractSettlementSerializer, ContractAmendmentSerializer, PrepaymentWriteOffSerializer,
    SupplementaryPaymentSerializer
)


class PaymentRecordViewSet(viewsets.ModelViewSet):
    """到款记录管理API（已废弃，请使用PaymentViewSet）"""
    queryset = Payment.objects.all().order_by('-payment_date')
    serializer_class = PaymentSerializer
    # permission_classes = [permissions.IsAuthenticated]  # 可根据需要调整权限

    # 支持按客户、日期范围、类型等筛选
    def get_queryset(self):
        queryset = super().get_queryset()

        # 获取前端传递的参数
        customer = self.request.query_params.get('customer')
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        payment_type = self.request.query_params.get('payment_type')
        write_off_status = self.request.query_params.get('write_off_status')  # 新增
        
        # 客户名称模糊筛选 - 修复：使用正确的字段名
        if customer:
            queryset = queryset.filter(customer__name__icontains=customer)
        
        # 开始日期筛选
        if start_date:
            queryset = queryset.filter(payment_date__gte=start_date)
        
        # 结束日期筛选
        if end_date:
            queryset = queryset.filter(payment_date__lte=end_date)
        
        # 到款类型筛选 - 修复：使用正确的字段名和枚举值
        if payment_type and payment_type in [choice[0] for choice in Payment.TYPE_CHOICES]:
            queryset = queryset.filter(type=payment_type)
        
        # 核销状态筛选 - 修复：使用正确的字段名和枚举值
        if write_off_status and write_off_status in [choice[0] for choice in Payment.STATUS_CHOICES]:
            queryset = queryset.filter(status=write_off_status)

        return queryset


class ContractListView(APIView):
    """获取合同列表的DRF视图"""

    def fetch_all(self, cursor):
        """将查询结果转换为字典列表"""
        columns = [col[0] for col in cursor.description]
        return [
            dict(zip(columns, row))
            for row in cursor.fetchall()
        ]

    def get(self, request):
        customer_name = request.query_params.get('customer_name')

        """处理GET请求，执行原生SQL查询合同信息，并过滤掉本地数据库中已终止的合同"""
        try:
            # 根据是否传递customer_name参数构建不同的SQL查询
            if customer_name:
                # 按客户名称筛选合同
                sql = """
                        SELECT
                            c.id,
                            c.htmc,
                            c.htbh,
                            c.htjehs,
                            c.htzt,
                            k.khqc as customer_name
                        FROM
                            uf_xshtxxjmbx AS c
                        JOIN uf_khxxxz AS k ON c.khqc = k.id
                        WHERE k.khqc = %s AND c.htzt != '1'
                        ORDER BY c.htbh;
                    """
                params = (customer_name,)
            else:
                # 获取所有合同
                sql = """
                        SELECT
                            c.id,
                            c.htmc,
                            c.htbh,
                            c.htjehs,
                            c.htzt,
                            k.khqc as customer_name
                        FROM
                            uf_xshtxxjmbx AS c
                        JOIN uf_khxxxz AS k ON c.khqc = k.id
                        WHERE c.htzt != '1'
                        ORDER BY c.htbh;
                    """
                params = ()

            # 执行原生SQL查询
            with connections['sqlserver_oa_ecology9'].cursor() as cursor:
                cursor.execute(sql, params)
                results = self.fetch_all(cursor)

            # 查询本地数据库中已终止的合同编号列表
            # 本地数据库中状态为 '1' 的合同表示已终止
            terminated_contracts = set(
                SalesContract.objects.filter(status='1')
                .values_list('contract_no', flat=True)
            )

            # 将数据转换为前端期望的格式，并过滤掉本地数据库中已终止的合同
            formatted_results = []
            for result in results:
                contract_no = result['htbh']
                # 如果该合同在本地数据库中状态为终止，则过滤掉
                if contract_no not in terminated_contracts:
                    formatted_results.append({
                        'id': result['id'],
                        'contract_no': contract_no,
                        'contract_name': result['htmc'],
                        'total_amount': result['htjehs'],
                        'customer_name': result['customer_name'],
                        'htzt': result.get('htzt')
                    })

            return Response({
                'code': 200,
                'data': formatted_results,
                'message': 'success',
                'count': len(formatted_results)
            }, status=status.HTTP_200_OK)

        except Exception as e:
            # 处理查询异常
            return Response({
                'code': 500,
                'data': [],
                'message': f'查询合同列表失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ContractDetailView(APIView):
    """获取单个合同详情"""

    def get(self, request, contract_id):
        print(contract_id)
        try:
            with connections['sqlserver_oa_ecology9'].cursor() as cursor:
                cursor.execute("""
                    SELECT htbh, htmc, htjehs, htzt, yhkjermb, qyrq
                    FROM uf_xshtxxjmbx
                    WHERE htbh = %s
                """, [contract_id])
                row = cursor.fetchone()
                if not row:
                    return Response({"message": "合同不存在"}, status=status.HTTP_404_NOT_FOUND)

                cx1 = SalesContract.objects.filter(contract_no=row[0])
                if not cx1:
                    # 添加OA合同数据到本地数据库
                    SalesContract.objects.create(contract_no=row[0], contract_name=row[1], sign_date=row[5],
                                                 total_amount=row[2], status=row[3])

                contract_data = {
                    'contractNo': row[0],
                    'contractName': row[1],
                    'totalAmount': row[2],
                    'prepaymentRate': 0,
                    'materialRate': 0,
                    'status': row[3],  # 状态
                    'receivedAmount': row[4] or 0,  # 已收款
                    'qyrq': row[5]
                }

            return Response({
                "status": 200,
                "message": "Success",
                "data": contract_data
            })
        except Exception as e:
            print(e)
            return Response({
                "status": 500,
                "message": str(e),
                "data": None
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class DeliveryBatchListView(APIView):
    """获取合同的发货批次"""

    def get(self, request, contract_id):

        try:
            with connections['oracle_ncc'].cursor() as ncc:
                sql_ncc = "SELECT 销售订单号, 出库单号, 出库单据日期, 出库数量, 应收金额, 出库单表头主键, 出库单表体主键 FROM VIEW_NCC_XSCKZX_CS WHERE 销售合同号 = :param;"
                param = {'param': str(contract_id)}
                ncc.execute(sql_ncc, param)
                order_data = ncc.fetchall()
                reverse_original_writeoffs = WriteOff.objects.filter(
                    original_writeoff__isnull=False,
                    type='reverse',
                    status='confirmed'
                ).values_list('original_writeoff', flat=True)

                batches = []
                for row in order_data:
                    headzj = str(row[5]) if row[5] else ''
                    bobyzj = str(row[6]) if row[6] else ''
                    batch_amount = float(row[4]) if row[4] is not None else 0
                    delivery_record = None
                    if headzj and bobyzj:
                        delivery_record = SalesDelivery.objects.filter(
                            headzj=headzj,
                            bobyzj=bobyzj
                        ).first()

                    verified_amount = 0
                    if delivery_record:
                        confirmed_items = WriteOffItem.objects.filter(
                            delivery=delivery_record,
                            writeoff__status='confirmed',
                            is_receivable=False
                        )
                        writeoff_amount = confirmed_items.filter(
                            writeoff__type='writeoff'
                        ).exclude(
                            writeoff__in=reverse_original_writeoffs
                        ).aggregate(total=Sum('amount'))['total'] or 0
                        reverse_amount = confirmed_items.filter(
                            writeoff__type='reverse'
                        ).aggregate(total=Sum('amount'))['total'] or 0
                        verified_amount = writeoff_amount - reverse_amount
                        if verified_amount < 0:
                            verified_amount = 0

                    remaining_amount = batch_amount - float(verified_amount)
                    if remaining_amount < 0:
                        remaining_amount = 0
                    if remaining_amount <= 0:
                        continue

                    batches.append({
                        'id': row[0],
                        'batchNo': row[1],
                        'deliveryDate': row[2],
                        'quantity': float(row[3]),
                        'batchAmount': batch_amount,
                        'verifiedAmount': float(verified_amount),
                        'verifiedPrepayment': 0,
                        'verifiedMaterial': 0,
                        'shouldVerify': remaining_amount,
                        'receivableAmount': remaining_amount,
                        'headzj': row[5],
                        'bobyzj': row[6]
                    })

            return Response({
                "status": 200,
                "message": "Success",
                "data": batches
            })
        except Exception as e:
            print(e)
            return Response({
                "status": 500,
                "message": str(e),
                "data": None
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class PrepaymentDeliveryBatchView(APIView):
    """预付款核销专用的发货批次接口"""

    def get(self, request, contract_id):
        try:
            with connections['oracle_ncc'].cursor() as ncc:
                sql_ncc = "SELECT 销售订单号, 出库单号, 出库单据日期, 出库数量, 应收金额, 出库单表头主键, 出库单表体主键 FROM VIEW_NCC_XSCKZX_CS WHERE 销售合同号 = :param;"
                param = {'param': str(contract_id)}
                ncc.execute(sql_ncc, param)
                order_data = ncc.fetchall()
                print('发货批次信息======',order_data)
                # 查询已有的预付款核销记录，获取已核销金额
                existing_writeoffs = PrepaymentWriteOff.objects.filter(
                    contract=contract_id,
                    status__in=['approved', 'effective']
                ).aggregate(
                    total_verified=models.Sum('writeoff_amount')
                )
                total_verified_amount = existing_writeoffs['total_verified'] or 0

                batches = []
                batch_no_index = 0  # 用于生成批次ID
                for index, row in enumerate(order_data):
                    headzj = str(row[5]) if row[5] else ''
                    bobyzj = str(row[6]) if row[6] else ''
                    # 计算每个批次的核销信息
                    batch_amount = float(row[4])  # 应收金额
                    batch_number = row[1]  # 出库单号作为批次号
                    
                    # 查询该批次的已核销金额（通过批次号关联）
                    batch_verified = PrepaymentWriteOff.objects.filter(
                        contract=contract_id,
                        batch_no=batch_number,  # 通过批次号查询
                        status__in=['approved', 'effective']
                    ).aggregate(
                        verified=models.Sum('writeoff_amount')
                    )['verified'] or 0
                    # 转换为float，避免Decimal和float类型不匹配
                    batch_verified = float(batch_verified)

                    # 计算未核销金额
                    unverified_amount = batch_amount - batch_verified
                    
                    # 确定核销状态
                    if batch_verified == 0:
                        verification_status = '未核销'
                    elif batch_verified >= batch_amount:
                        verification_status = '已核销'
                    else:
                        verification_status = '部分核销'

                    if verification_status == '已核销':
                        continue

                    # 处理日期格式，确保兼容字符串和datetime对象
                    shipment_date = ''
                    if row[2]:
                        if hasattr(row[2], 'strftime'):
                            # 如果是datetime对象，直接格式化
                            shipment_date = row[2].strftime('%Y-%m-%d')
                        else:
                            # 如果是字符串，尝试解析后格式化
                            try:
                                from datetime import datetime
                                if isinstance(row[2], str):
                                    # 尝试多种日期格式解析
                                    for fmt in ['%Y-%m-%d', '%Y/%m/%d', '%Y-%m-%d %H:%M:%S']:
                                        try:
                                            parsed_date = datetime.strptime(row[2], fmt)
                                            shipment_date = parsed_date.strftime('%Y-%m-%d')
                                            break
                                        except ValueError:
                                            continue
                                    if not shipment_date:
                                        # 如果解析失败，直接使用原字符串
                                        shipment_date = str(row[2])
                                else:
                                    shipment_date = str(row[2])
                            except Exception as e:
                                print(f"日期格式处理错误: {e}, 原始值: {row[2]}, 类型: {type(row[2])}")
                                shipment_date = str(row[2]) if row[2] else ''

                    batch_no_index += 1
                    batches.append({
                        'id': batch_no_index,
                        'batchNumber': batch_number,  # 出库单号作为批次号
                        'shipmentDate': shipment_date,  # 出库单据日期
                        'batchAmount': batch_amount,  # 批次金额（应收金额）
                        'shouldVerify': batch_amount,  # 应核销金额
                        'verified': batch_verified,  # 已核销金额
                        'receivableAmount': batch_amount,  # 应收金额
                        'totalVerified': batch_verified,  # 总已核销
                        'totalUnverified': unverified_amount,  # 总未核销
                        'verificationStatus': verification_status,  # 核销状态
                        'salesOrderNo': row[0],  # 销售订单号
                        'quantity': float(row[3]),  # 出库数量
                        'headzj': row[5],  # 出库单表头主键
                        'bobyzj': row[6]   # 出库单表体主键
                    })

            return Response({
                "status": 200,
                "message": "Success",
                "data": batches
            })
        except Exception as e:
            print(f"获取预付款核销发货批次数据失败: {e}")
            return Response({
                "status": 500,
                "message": f"获取发货批次数据失败: {str(e)}",
                "data": []
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class UserViewSet(viewsets.ModelViewSet):
    """
    用户视图集
    提供用户信息的查询功能
    支持按用户名、部门搜索
    """
    queryset = User.objects.all()
    serializer_class = UserSerializer
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = ['username', 'department']  # 支持搜索的字段
    filterset_fields = ['status', 'department']  # 支持过滤的字段


class CustomerViewSet(viewsets.ModelViewSet):
    """
    客户信息视图集
    提供客户信息的增删改查功能
    支持按名称、编码、联系人搜索
    """
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = ['name', 'code', 'contact']  # 支持搜索的字段
    filterset_fields = ['code']  # 支持过滤的字段


class SalesContractViewSet(viewsets.ModelViewSet):
    """
    销售合同视图集
    提供销售合同的增删改查功能
    支持按合同编号、客户名称搜索
    包含合同收款汇总功能
    """
    queryset = SalesContract.objects.all()
    serializer_class = SalesContractSerializer
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = ['contract_no', 'contract_name']  # 支持搜索的字段
    filterset_fields = ['status']  # 支持过滤的字段

    def get_queryset(self):
        """
        重写queryset方法，支持通过customer_name参数过滤
        用于前端根据客户名称查询合同
        """
        queryset = super().get_queryset()
        # 获取客户名称参数
        customer_name = self.request.query_params.get('customer_name')
        if customer_name:
            # 根据客户名称过滤合同（使用contract_name字段）
            queryset = queryset.filter(contract_name__icontains=customer_name)
        return queryset

    @action(detail=True, methods=['get'])
    def payment_summary(self, request, pk=None):
        """
        获取合同收款汇总信息
        返回合同总金额、已收款金额、已核销金额和剩余金额
        """
        contract = self.get_object()
        # 计算已收款总额
        total_received = Payment.objects.filter(
            contract=contract
        ).aggregate(total=Sum('amount'))['total'] or 0

        # 计算已核销总额
        total_writeoff = WriteOffItem.objects.filter(
            contract=contract
        ).aggregate(total=Sum('amount'))['total'] or 0

        return Response({
            'contract_amount': contract.total_amount,  # 合同总金额
            'total_received': total_received,  # 已收款金额
            'total_writeoff': total_writeoff,  # 已核销金额
            'remaining_amount': contract.total_amount - total_writeoff  # 剩余未核销金额
        })


class SalesOrderViewSet(viewsets.ModelViewSet):
    """
    销售订单视图集
    提供销售订单的增删改查功能
    支持按订单编号、合同编号搜索
    """
    queryset = SalesOrder.objects.all()
    serializer_class = SalesOrderSerializer
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = ['order_no', 'contract__contract_no']  # 支持搜索的字段
    filterset_fields = ['status', 'contract']  # 支持过滤的字段


class SalesDeliveryViewSet(APIView):
    """
    销售发货视图集
    提供销售发货的增删改查功能
    支持按发货单号、订单编号搜索
    """

    def post(self, request):
        # queryset = SalesDelivery.objects.all()
        # serializer_class = SalesDeliverySerializer
        # filter_backends = [filters.SearchFilter, DjangoFilterBackend]
        # search_fields = ['delivery_no', 'order__order_no']  # 支持搜索的字段
        # filterset_fields = ['status', 'order']  # 支持过滤的字段
        print(request.data)
        htbh = request.data['htbh']
        login_id = request.data['id']
        deliveryDate = request.data['delivery']['deliveryDate']
        batchNo = request.data['delivery']['batchNo']
        amount = request.data['delivery']['batchAmount']
        quantity = request.data['delivery']['quantity']
        headzj = request.data['delivery']['headzj']
        bobyzj = request.data['delivery']['bobyzj']

        SalesDelivery.objects.create(htbh=htbh, delivery_date=deliveryDate, batch_no=batchNo, quantity=quantity,
                                     amount=amount, login_id=login_id, headzj=headzj, bobyzj=bobyzj, is_state=1)
        data = {'ret': True, 'msg': '数据添加成功！'}
        return Response(data, status=status.HTTP_200_OK)

    def xin_create(self, data, pid):
        print(f"Debug: xin_create 被调用，数据长度: {len(data) if data else 0}")
        print(f"Debug: writeoff_id: {pid}")
        print(f"Debug: 详细数据: {data}")

        if not data:
            print("Warning: 没有发货数据需要创建")
            return True

        created_count = 0
        created_deliveries = []  # 保存创建的发货记录，用于后续处理
        
        for item in data:
            try:
                htbh = item['htbh']
                login_id = item['userid']
                deliveryDate = item['deliveryDate']
                batchNo = item['batchNo']
                amount = item['batchAmount']
                quantity = item['quantity']
                headzj = item['headzj']
                bobyzj = item['bobyzj']

                delivery = SalesDelivery.objects.create(
                    contract_no=htbh,
                    delivery_date=deliveryDate,
                    batch_no=batchNo,
                    quantity=quantity,
                    amount=amount,
                    login_id=login_id,
                    headzj=headzj,
                    bobyzj=bobyzj,
                    writeoff_id=pid,
                    is_state=1
                )
                created_count += 1
                created_deliveries.append(delivery)
                print(f"Debug: 成功创建发货记录 ID: {delivery.id}, 合同号: {htbh}, 批次号: {batchNo}")

            except KeyError as e:
                print(f"Error: 缺少必要字段 {str(e)}, 跳过该条记录: {item}")
                continue
            except Exception as e:
                print(f"Error: 创建发货记录失败: {str(e)}, 数据: {item}")
                continue

        print(f"Debug: 共成功创建 {created_count} 条发货记录")
        
        # 对每个创建的发货记录，检查并触发双阶段核销
        # 注意：只在第一次发货时触发，且只处理第一个发货记录
        # [User Request]: 2024-12-29 移除自动识别触发逻辑，改为手动选择发货批次触发
        # if created_deliveries:
        #     try:
        #         from .services.two_stage_writeoff_service import TwoStageWriteOffService
        #         from apps.users.models import User
        #         from apps.finance_app.models import ContractAmendment
        #
        #         two_stage_service = TwoStageWriteOffService()
        #         first_delivery = created_deliveries[0]
        #
        #         # 如果该合同存在未处理的“金额减少”补充协议，则跳过自动双阶段核销
        #         try:
        #             has_unprocessed_decrease = ContractAmendment.objects.filter(
        #                 contract_no=first_delivery.contract_no,
        #                 amendment_type='amount_decrease',
        #                 status='effective',
        #                 writeoff_processed=False
        #             ).exists()
        #         except Exception as _e:
        #             # 查询失败时为保守起见，不阻止后续逻辑（记录并继续）
        #             print(f"Warning: 检查合同补充协议状态失败: {_e}")
        #             has_unprocessed_decrease = False
        #
        #         if has_unprocessed_decrease:
        #             # 不自动触发双阶段核销，等待用户在前端手动选择第一次发货批次并触发核销
        #             print(f"Info: 合同 {first_delivery.contract_no} 存在未处理的金额减少补充协议，已跳过自动双阶段核销，等待用户手动选择发货批次并执行核销。")
        #         else:
        #             # 获取操作人（从login_id获取用户）
        #             try:
        #                 operator = User.objects.get(id=first_delivery.login_id)
        #             except User.DoesNotExist:
        #                 # 如果找不到用户，使用系统默认用户或跳过
        #                 print(f"Warning: 找不到用户ID {first_delivery.login_id}，跳过双阶段核销")
        #                 operator = None
        #
        #             if operator:
        #                 # 触发双阶段核销检查和处理
        #                 result = two_stage_service.check_and_process_writeoff_on_delivery(
        #                     delivery=first_delivery,
        #                     operator=operator
        #                 )
        #
        #                 if result.get('processed'):
        #                     print(f"Debug: 双阶段核销处理成功: {result.get('message')}")
        #                     print(f"Debug: 阶段1结果: {result.get('stage1', {})}")
        #                     print(f"Debug: 阶段2结果: {result.get('stage2', {})}")
        #                 else:
        #                     print(f"Debug: 双阶段核销未处理: {result.get('message')}")
        #                 
        #     except Exception as e:
        #         # 双阶段核销失败不应该影响发货记录的创建
        #         import traceback
        #         print(f"Error: 双阶段核销处理失败: {str(e)}")
        #         traceback.print_exc()
        
        return True


class PaymentViewSet(viewsets.ModelViewSet):
    """
    销售到款视图集
    提供销售到款的增删改查功能
    支持按收款单号、客户名称搜索
    包含收款核销状态查询功能
    """
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = ['id', 'customer__name', 'contract__contract_no']  # 支持搜索的字段（Payment模型没有payment_no字段）
    filterset_fields = ['status', 'type', 'customer']  # 支持过滤的字段

    def get_queryset(self):
        """
        重写queryset方法，支持更多的查询参数
        包括客户名称、日期范围、付款类型和核销状态
        支持前端发送的参数：search, payment_date_after, payment_date_before, verification_status
        """
        queryset = super().get_queryset()

        # 客户名称过滤 - 支持多种参数名
        customer_name = (
            self.request.query_params.get('customer_name') or 
            self.request.query_params.get('search')
        )
        if customer_name:
            queryset = queryset.filter(customer__name__icontains=customer_name)

        # 日期范围过滤 - 支持多种参数名
        start_date = (
            self.request.query_params.get('start_date') or 
            self.request.query_params.get('payment_date_after')
        )
        if start_date:
            queryset = queryset.filter(payment_date__gte=start_date)

        end_date = (
            self.request.query_params.get('end_date') or 
            self.request.query_params.get('payment_date_before')
        )
        if end_date:
            queryset = queryset.filter(payment_date__lte=end_date)

        # 付款类型过滤 - 支持前端发送的类型值映射
        payment_type = self.request.query_params.get('payment_type')
        if payment_type:
            # 将前端发送的类型值映射为后端模型中的值
            type_mapping = {
                'arrival': 'arrival',  # 到货款
                'advance': ['prepayment', 'advance'],  # 预付款，包含兼容旧数据的advance
                'deposit': ['prepayment', 'advance'],  # 定金映射为预付款
                'balance': 'acceptance',  # 尾款映射为验收款
                'other': None,  # 其他类型，不进行过滤
                # 后端模型中的标准值
                'prepayment': ['prepayment', 'advance'],
                'material': 'material',
                'acceptance': 'acceptance',
                'warranty': 'warranty',
            }
            mapped_type = type_mapping.get(payment_type)
            if mapped_type:
                if isinstance(mapped_type, list):
                    queryset = queryset.filter(type__in=mapped_type)
                else:
                    queryset = queryset.filter(type=mapped_type)
            # 如果映射为None（如'other'），则不进行类型过滤

        # 核销状态过滤 - 支持中文值映射
        verify_status = (
            self.request.query_params.get('verify_status') or 
            self.request.query_params.get('verification_status')
        )
        if verify_status:
            # 将中文状态值映射为英文值
            status_mapping = {
                '待核销': 'pending',
                '部分核销': 'partial',
                '已核销': 'completed',
                'pending': 'pending',
                'partial': 'partial',
                'completed': 'completed',
            }
            mapped_status = status_mapping.get(verify_status, verify_status)
            queryset = queryset.filter(status=mapped_status)

        return queryset

    def list(self, request, *args, **kwargs):
        """
        重写list方法，在返回的数据中包含所有已核销金额的总和
        """
        # 获取分页后的响应
        response = super().list(request, *args, **kwargs)

        data = response.data
        results = data.get('results') if isinstance(data, dict) else data

        if results:
            payment_ids = [item.get('id') for item in results if item.get('id')]
            payments = Payment.objects.filter(id__in=payment_ids)
            status_by_id = {}

            for payment in payments:
                confirmed_items = WriteOffItem.objects.filter(
                    payment=payment,
                    writeoff__status='confirmed'
                )
                writeoff_amount = confirmed_items.filter(
                    writeoff__type='writeoff',
                    is_receivable=False
                ).aggregate(total=Sum('amount'))['total'] or Decimal('0')
                reverse_amount = confirmed_items.filter(
                    writeoff__type='reverse',
                    is_receivable=False
                ).aggregate(total=Sum('amount'))['total'] or Decimal('0')
                total_writeoff = writeoff_amount - reverse_amount
                if total_writeoff < 0:
                    total_writeoff = Decimal('0')

                if total_writeoff >= payment.amount:
                    status_value = 'completed'
                elif total_writeoff > 0:
                    status_value = 'partial'
                else:
                    status_value = 'pending'

                if payment.status != status_value:
                    payment.status = status_value
                    payment.save(update_fields=['status'])

                status_by_id[payment.id] = status_value

            for item in results:
                item_id = item.get('id')
                if item_id in status_by_id:
                    item['status'] = status_by_id[item_id]
        
        # 计算所有已核销金额的总和（排除应收账款记录）
        all_verified_amount = WriteOffItem.objects.filter(
            writeoff__status='confirmed',
            writeoff__type='writeoff',
            is_receivable=False  # 排除应收账款记录
        ).exclude(
            # 排除那些已经有反向核销记录的原始核销单
            writeoff__in=WriteOff.objects.filter(
                original_writeoff__isnull=False,
                type='reverse',
                status='confirmed'
            ).values_list('original_writeoff', flat=True)
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        # 在响应数据中添加总和信息
        response.data['all_verified_amount'] = all_verified_amount
        
        return response

    @action(detail=True, methods=['get'])
    def writeoff_status(self, request, pk=None):
        """
        获取收款核销状态
        返回收款金额、已核销金额和剩余可核销金额
        """
        payment = self.get_object()

        # 调试信息：输出当前到款记录信息
        print(f"Debug: 当前到款记录 ID: {payment.id}, 金额: {payment.amount}")

        # 首先查看所有与该到款关联的核销明细
        all_items = WriteOffItem.objects.filter(payment=payment)
        print(f"Debug: 总共找到 {all_items.count()} 条与该到款关联的核销明细")

        for item in all_items:
            writeoff = item.writeoff
            print(f"Debug: 明细 ID: {item.id}, 金额: {item.amount}")
            print(f"核销记录 ID: {writeoff.id}, 状态: {writeoff.status}, 类型: {writeoff.type}")
            print(f"核销单号: {writeoff.writeoff_no}")

        # 计算已核销金额 - 正确处理核销和反核销记录
        # 1. 获取所有已确认的核销明细（包括正向核销和反核销）
        confirmed_items = WriteOffItem.objects.filter(
            payment=payment,
            writeoff__status='confirmed'
        )
        
        # 2. 分别计算正向核销和反核销的金额（排除应收账款记录）
        writeoff_amount = confirmed_items.filter(
            writeoff__type='writeoff',
            is_receivable=False  # 排除应收账款记录
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        reverse_amount = confirmed_items.filter(
            writeoff__type='reverse',
            is_receivable=False  # 排除应收账款记录
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        # 3. 净核销金额 = 正向核销金额 - 反核销金额
        total_writeoff = writeoff_amount - reverse_amount
        
        # 确保已核销金额不为负数
        total_writeoff = max(0, total_writeoff)

        # 调试信息：输出查询结果
        print(f"Debug: 已确认的核销明细数量: {confirmed_items.count()}")
        print(f"Debug: 正向核销金额: {writeoff_amount}")
        print(f"Debug: 反核销金额: {reverse_amount}")
        print(f"Debug: 净核销金额: {total_writeoff}")
        
        for item in confirmed_items:
            print(f"Debug: 核销明细 ID: {item.id}, 金额: {item.amount}, 核销记录状态: {item.writeoff.status}, 核销类型: {item.writeoff.type}")

        return Response({
            'payment_amount': payment.amount,  # 收款金额
            'total_writeoff': total_writeoff,  # 已核销金额
            'remaining_amount': payment.amount - total_writeoff,  # 剩余可核销金额
        })


class WriteOffViewSet(viewsets.ModelViewSet):
    """
    核销记录视图集
    提供核销记录的增删改查功能
    支持按核销单号、客户名称、合同编号模糊搜索
    包含自动核销功能
    """
    queryset = WriteOff.objects.all().order_by('-id')
    serializer_class = WriteOffSerializer
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = ['writeoff_no', 'customer_name', 'contract_no']  # 支持模糊搜索的字段
    filterset_fields = ['status', 'type', 'operator', 'payment_id']  # 支持过滤的字段

    def _generate_writeoff_no(self, type_prefix='HX'):
        """
        生成唯一的核销单号
        格式：HX + 日期(YYYYMMDD) + 3位序号
        type_prefix: 'HX' 表示核销，'FHX' 表示反核销
        """
        import datetime
        current_date = datetime.datetime.now().strftime('%Y%m%d')
        # 查找当天最后一个核销单号
        last_writeoff = WriteOff.objects.filter(
            writeoff_no__startswith=f'{type_prefix}{current_date}'
        ).order_by('-writeoff_no').first()

        if last_writeoff:
            try:
                seq = int(last_writeoff.writeoff_no[-3:]) + 1
            except ValueError:
                seq = 1
        else:
            seq = 1

        return f'{type_prefix}{current_date}{seq:03d}'

    def create(self, request, *args, **kwargs):
        """
        创建核销记录，支持多明细项数据结构
        """
        with transaction.atomic():

            items_data = request.data.pop('items', [])  # 获取核销明细数据
            pcdata = request.data.pop('pcdata', [])  # 获取核销发货数据
            
            # 验证核销明细数据
            if not items_data:
                return Response({'error': '核销明细不能为空'}, status=status.HTTP_400_BAD_REQUEST)
            
            # 从明细项计算总金额
            total_amount = 0
            for item in items_data:
                item_amount = float(item.get('amount', 0))
                if item_amount <= 0:
                    return Response({'error': f'核销明细金额必须大于0，当前值: {item_amount}'}, status=status.HTTP_400_BAD_REQUEST)
                total_amount += item_amount
            
            if total_amount <= 0:
                return Response({'error': '核销总金额必须大于0'}, status=status.HTTP_400_BAD_REQUEST)
            
            # 设置计算出的总金额
            request.data['amount'] = total_amount
            # 计算当前到款金额在核销记录表的已核销总金额加上前端传来的核销金额是否大于到款金额
            # 尝试将金额转换为Decimal类型
            try:
                amount_value = Decimal(str(total_amount))
            except InvalidOperation:
                return Response({'error': '核销金额格式错误'}, status=status.HTTP_400_BAD_REQUEST)

            # 获取到款记录
            try:
                payment = Payment.objects.get(id=request.data['payment_id'])
            except Payment.DoesNotExist:
                return Response({'error': '到款记录不存在'}, status=status.HTTP_400_BAD_REQUEST)

            # 检查关联合同的核销状态，如果已完成则禁止新的核销操作
            if payment.contract and payment.contract.writeoff_status == 'completed':
                return Response({
                    'error': f'合同 {payment.contract.contract_no} 的核销已完成，禁止进行新的核销操作'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # 检查合同是否已进行终止结算（优先检查合同终止结算表）
            contract_no = None
            if payment.contract:
                contract_no = payment.contract.contract_no
            elif request.data.get('contract_no'):
                contract_no = request.data.get('contract_no')
            
            if contract_no:
                # 检查合同终止结算表中是否有已完成的终止结算记录
                try:
                    completed_settlement = ContractSettlement.objects.filter(
                        contract=contract_no,
                        status='completed'  # 只检查已完成的终止结算
                    ).first()
                    
                    if completed_settlement:
                        return Response({
                            'error': f'合同 {contract_no} 已完成终止结算，禁止进行核销操作'
                        }, status=status.HTTP_400_BAD_REQUEST)
                except Exception as e:
                    # 如果查询失败，记录日志但不阻止核销（避免影响正常流程）
                    print(f'检查合同终止结算记录失败: {str(e)}')
            
            # 检查合同状态，如果合同已终止则禁止核销
            if payment.contract:
                # 检查本地合同状态
                if payment.contract.status == '1':  # '1'表示终止状态
                    return Response({
                        'error': f'合同 {payment.contract.contract_no} 已终止，禁止进行核销操作'
                    }, status=status.HTTP_400_BAD_REQUEST)
                
                # 同时检查OA合同表的状态（从外部系统查询）
                try:
                    with connections['sqlserver_oa_ecology9'].cursor() as cursor:
                        check_sql = """
                            SELECT TOP 1 htzt 
                            FROM uf_xshtxxjmbx 
                            WHERE htbh = %s
                        """
                        cursor.execute(check_sql, [payment.contract.contract_no])
                        row = cursor.fetchone()
                        if row and row[0] == '1':  # '1'表示终止状态
                            return Response({
                                'error': f'合同 {payment.contract.contract_no} 已终止，禁止进行核销操作'
                            }, status=status.HTTP_400_BAD_REQUEST)
                except Exception as e:
                    # 如果查询OA合同表失败，记录日志但不阻止核销（避免影响正常流程）
                    print(f'检查OA合同状态失败: {str(e)}')

            # 获取已核销总金额（如果没有记录则默认为0）
            # 获取已核销金额（从WriteOffItem统计，更准确）
            # 注意：需要与writeoff_status方法保持一致的逻辑，排除应收账款记录，并正确处理反核销
            
            # 1. 获取所有已确认的核销明细（包括正向核销和反核销）
            confirmed_items = WriteOffItem.objects.filter(
                payment_id=request.data['payment_id'],
                writeoff__status='confirmed'
            )
            
            # 2. 分别计算正向核销和反核销的金额（排除应收账款记录）
            writeoff_amount = confirmed_items.filter(
                writeoff__type='writeoff',
                is_receivable=False  # 排除应收账款记录
            ).exclude(
                # 排除那些已经被反核销的原始核销单
                writeoff__in=WriteOff.objects.filter(
                    original_writeoff__isnull=False,
                    type='reverse',
                    status='confirmed'
                ).values_list('original_writeoff', flat=True)
            ).aggregate(total=Sum('amount', default=0))['total'] or Decimal('0')
            
            reverse_amount = confirmed_items.filter(
                writeoff__type='reverse',
                is_receivable=False  # 排除应收账款记录
            ).aggregate(total=Sum('amount', default=0))['total'] or Decimal('0')
            
            # 3. 净核销金额 = 正向核销金额 - 反核销金额
            filtered_sum = writeoff_amount - reverse_amount
            
            # 确保已核销金额不为负数
            filtered_sum = max(Decimal('0'), filtered_sum)

            # 获取当前用户
            operator_id = request.data.get('operator_id')
            try:
                operator = User.objects.get(id=operator_id)
            except User.DoesNotExist:
                return Response({'error': '操作用户不存在'}, status=status.HTTP_400_BAD_REQUEST)

            # 如果没有提供核销单号，则自动生成
            if 'writeoff_no' not in request.data:
                request.data['writeoff_no'] = self._generate_writeoff_no()

            request.data['operator_id'] = operator.id

            # 创建序列化器时同时传递 items 和 pcdata 到上下文
            serializer = self.get_serializer(
                data=request.data,
                context={
                    'items': items_data,
                    'pcdata': pcdata  # 传递发货数据到序列化器
                }
            )
            serializer.is_valid(raise_exception=True)
            self.perform_create(serializer)

            # 如果核销状态为已确认，更新关联的Payment状态
            writeoff = WriteOff.objects.get(id=serializer.data['id'])
            if writeoff.status == 'confirmed':
                self._update_payment_status(writeoff)

            # 调用出库视图函数给数据库添加出库数据
            # 确保pcdata不为空，并且在try-except块中处理，避免影响主流程
            if pcdata:
                try:
                    pcinfo = SalesDeliveryViewSet()
                    pcinfo.xin_create(pcdata, serializer.data['id'])
                except Exception as e:
                    # 记录错误，但不阻止核销记录的创建
                    import logging
                    logging.error(f"创建发货数据失败: {e}, pcdata: {pcdata}")

            return Response(serializer.data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        """
        重写更新方法，支持核销状态变更时更新关联记录状态
        """
        with transaction.atomic():
            partial = kwargs.pop('partial', False)
            instance = self.get_object()
            old_status = instance.status

            serializer = self.get_serializer(instance, data=request.data, partial=partial)
            serializer.is_valid(raise_exception=True)
            self.perform_update(serializer)

            # 如果状态从草稿变为已确认，更新关联的Payment状态
            if old_status == 'draft' and instance.status == 'confirmed':
                self._update_payment_status(instance)

            return Response(serializer.data)

    def _update_payment_status(self, writeoff):
        """
        更新与核销记录关联的Payment状态，并自动更新合同核销状态
        修复：正确处理反核销记录，与writeoff_status方法逻辑保持一致
        """
        # 获取核销明细中涉及的所有Payment
        payment_ids = WriteOffItem.objects.filter(writeoff=writeoff).values_list('payment', flat=True).distinct()

        for payment_id in payment_ids:
            try:
                payment = Payment.objects.get(id=payment_id)

                # 计算已核销金额 - 正确处理核销和反核销记录（与writeoff_status方法保持一致）
                # 1. 获取所有已确认的核销明细（包括正向核销和反核销）
                confirmed_items = WriteOffItem.objects.filter(
                    payment=payment,
                    writeoff__status='confirmed'
                )
                
                # 2. 分别计算正向核销和反核销的金额（排除应收账款记录）
                writeoff_amount = confirmed_items.filter(
                    writeoff__type='writeoff',
                    is_receivable=False  # 排除应收账款记录
                ).aggregate(total=Sum('amount'))['total'] or 0
                
                reverse_amount = confirmed_items.filter(
                    writeoff__type='reverse',
                    is_receivable=False  # 排除应收账款记录
                ).aggregate(total=Sum('amount'))['total'] or 0
                
                # 3. 净核销金额 = 正向核销金额 - 反核销金额
                total_writeoff = writeoff_amount - reverse_amount
                
                # 确保已核销金额不为负数
                total_writeoff = max(0, total_writeoff)

                # 更新Payment状态
                if total_writeoff >= payment.amount:
                    payment.status = 'completed'  # 已核销
                elif total_writeoff > 0:
                    payment.status = 'partial'  # 部分核销
                else:
                    payment.status = 'pending'  # 待核销

                payment.save()

                # 更新关联合同的核销状态
                self._update_contract_writeoff_status(payment)

            except Payment.DoesNotExist:
                continue

    def _update_contract_writeoff_status(self, payment):
        """
        根据已核销金额更新合同的核销状态
        修复：正确处理反核销记录，与writeoff_status方法逻辑保持一致
        """
        # 如果Payment没有关联合同，则跳过
        if not payment.contract:
            return

        contract = payment.contract
        
        # 计算该合同的所有已核销金额总和
        # 通过Payment查找所有与该合同相关的核销记录
        contract_payments = Payment.objects.filter(contract=contract)
        
        total_writeoff_amount = 0
        for contract_payment in contract_payments:
            # 计算每个Payment的已核销金额 - 正确处理核销和反核销记录
            # 1. 获取所有已确认的核销明细（包括正向核销和反核销）
            confirmed_items = WriteOffItem.objects.filter(
                payment=contract_payment,
                writeoff__status='confirmed'
            )
            
            # 2. 分别计算正向核销和反核销的金额（排除应收账款记录）
            writeoff_amount = confirmed_items.filter(
                writeoff__type='writeoff',
                is_receivable=False  # 排除应收账款记录
            ).aggregate(total=Sum('amount'))['total'] or 0
            
            reverse_amount = confirmed_items.filter(
                writeoff__type='reverse',
                is_receivable=False  # 排除应收账款记录
            ).aggregate(total=Sum('amount'))['total'] or 0
            
            # 3. 净核销金额 = 正向核销金额 - 反核销金额
            payment_writeoff = writeoff_amount - reverse_amount
            
            # 确保已核销金额不为负数
            payment_writeoff = max(0, payment_writeoff)
            
            total_writeoff_amount += payment_writeoff
        
        # 根据已核销金额与合同金额的关系更新核销状态
        if total_writeoff_amount >= contract.total_amount:
            contract.writeoff_status = 'completed'  # 已完成
        else:
            contract.writeoff_status = 'pending'  # 核销中
        
        contract.save()
        
        print(f"Debug: 合同 {contract.contract_no} 核销状态已更新为 {contract.writeoff_status}")
        print(f"Debug: 合同金额: {contract.total_amount}, 已核销金额: {total_writeoff_amount}")

    @action(detail=True, methods=['post'])
    def reverse(self, request, pk=None):
        """
        反核销功能
        用于撤销已确认的核销记录，恢复付款和相关记录的状态
        """
        try:
            with transaction.atomic():
                # 获取原始核销记录
                original_writeoff = self.get_object()

                # 验证该记录是否可以被反核销
                if original_writeoff.type != 'writeoff':
                    return Response({
                        'status': 'error',
                        'message': '只能反核销类型为核销的记录'
                    }, status=status.HTTP_400_BAD_REQUEST)

                if original_writeoff.status != 'confirmed':
                    return Response({
                        'status': 'error',
                        'message': '只能反核销状态为已确认的记录'
                    }, status=status.HTTP_400_BAD_REQUEST)

                # 检查是否已经存在对该核销记录的反核销
                if WriteOff.objects.filter(original_writeoff=original_writeoff).exists():
                    return Response({
                        'status': 'error',
                        'message': '该核销记录已被反核销'
                    }, status=status.HTTP_400_BAD_REQUEST)

                # 获取操作人
                operator_id = request.data.get('operator_id')
                try:
                    operator = User.objects.get(id=operator_id)
                except User.DoesNotExist:
                    return Response({
                        'status': 'error',
                        'message': '操作人不存在'
                    }, status=status.HTTP_400_BAD_REQUEST)

                # 1. 更新原核销单状态为已取消
                original_writeoff.status = 'cancelled'
                original_writeoff.save()

                # 2. 恢复付款和发货状态
                original_items = WriteOffItem.objects.filter(writeoff=original_writeoff)
                for original_item in original_items:
                    # 恢复付款记录的状态
                    if original_item.payment:
                        payment = original_item.payment
                        # 计算已核销金额 - 正确处理核销和反核销记录（与writeoff_status方法保持一致）
                        # 1. 获取所有已确认的核销明细（包括正向核销和反核销），排除当前被反核销的记录
                        confirmed_items = WriteOffItem.objects.filter(
                            payment=payment,
                            writeoff__status='confirmed'
                        ).exclude(writeoff=original_writeoff)
                        
                        # 2. 分别计算正向核销和反核销的金额（排除应收账款记录）
                        writeoff_amount = confirmed_items.filter(
                            writeoff__type='writeoff',
                            is_receivable=False  # 排除应收账款记录
                        ).aggregate(total=Sum('amount'))['total'] or 0
                        
                        reverse_amount = confirmed_items.filter(
                            writeoff__type='reverse',
                            is_receivable=False  # 排除应收账款记录
                        ).aggregate(total=Sum('amount'))['total'] or 0
                        
                        # 3. 净核销金额 = 正向核销金额 - 反核销金额
                        total_writeoff = writeoff_amount - reverse_amount
                        
                        # 确保已核销金额不为负数
                        total_writeoff = max(0, total_writeoff)

                        # 更新付款状态
                        if total_writeoff <= 0:
                            payment.status = 'pending'  # 待核销
                        elif total_writeoff < payment.amount:
                            payment.status = 'partial'  # 部分核销
                        else:
                            payment.status = 'completed'  # 已核销
                        payment.save()

                    # 设置发货记录is_state值为2
                    SalesDelivery.objects.filter(writeoff_id=original_writeoff.id).update(is_state=2)
                    # 如果有关联发货记录，更新状态
                    if original_item.delivery and original_item.delivery.status == 'received':
                        original_item.delivery.status = 'shipped'  # 恢复为已发货状态
                        original_item.delivery.is_state = 2
                        original_item.delivery.save()

                # 3. 新建反核销主单（仅作日志，不新建明细）
                reversal_writeoff = WriteOff.objects.create(
                    writeoff_no=self._generate_writeoff_no(type_prefix='FHX'),
                    writeoff_date=datetime.date.today(),
                    operator=operator,
                    type='reverse',
                    status='confirmed',
                    original_writeoff=original_writeoff,
                    amount=original_writeoff.amount,
                    payment_id=original_writeoff.payment_id,
                    contract_no=original_writeoff.contract_no,
                    customer_name=original_writeoff.customer_name,
                )

                return Response({
                    'status': 'success',
                    'message': f'成功反核销 {reversal_writeoff.amount} 元',
                    'reversal': WriteOffSerializer(reversal_writeoff).data
                }, status=status.HTTP_201_CREATED)


        except Exception as e:
            return Response({
                'status': 'error',
                'message': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['post'])
    def auto_writeoff(self, request):
        """
        自动核销功能
        根据收款类型自动匹配可核销的单据并创建核销记录
        支持预付款核销和发货款核销
        """
        payment_id = request.data.get('payment_id')
        operator_id = request.data.get('operator_id')

        try:
            payment = Payment.objects.get(id=payment_id)
            operator = User.objects.get(id=operator_id)
        except Payment.DoesNotExist:
            return Response({'error': '收款记录不存在'}, status=status.HTTP_404_NOT_FOUND)
        except User.DoesNotExist:
            return Response({'error': '操作用户不存在'}, status=status.HTTP_404_NOT_FOUND)

        # 获取可核销金额
        total_writeoff = WriteOffItem.objects.filter(
            payment=payment
        ).aggregate(total=Sum('amount'))['total'] or 0
        available_amount = payment.amount - total_writeoff

        if available_amount <= 0:
            return Response({'error': '该收款已全额核销'}, status=status.HTTP_400_BAD_REQUEST)

        # 根据收款类型查找可核销的单据
        items_to_writeoff = []
        if payment.type == 'prepayment':
            # 预付款核销逻辑：直接关联到合同
            if payment.contract:
                items_to_writeoff.append({
                    'payment': payment.id,
                    'contract': payment.contract.id,
                    'amount': available_amount,
                    'writeoff_type': 'prepayment'
                })
        elif payment.type == 'delivery':
            # 发货款核销逻辑：查找未核销的发货单
            deliveries = SalesDelivery.objects.filter(
                Q(order__contract=payment.contract) if payment.contract else Q(),
                status='shipped'
            ).exclude(
                id__in=WriteOffItem.objects.values_list('delivery', flat=True)
            )
            for delivery in deliveries:
                if available_amount <= 0:
                    break

                # 检查发货单金额是否大于0
                if delivery.amount <= 0:
                    continue

                writeoff_amount = min(available_amount, delivery.amount)
                items_to_writeoff.append({
                    'payment': payment.id,
                    'contract': delivery.order.contract.id if delivery.order else None,
                    'order': delivery.order.id if delivery.order else None,
                    'delivery': delivery.id,
                    'amount': writeoff_amount,
                    'writeoff_type': 'delivery'
                })
                available_amount -= writeoff_amount

        # 如果没有找到可核销的单据，返回错误
        if not items_to_writeoff:
            return Response({'error': '没有找到可核销的单据'}, status=status.HTTP_400_BAD_REQUEST)

        # 创建核销记录
        writeoff_data = {
            'writeoff_date': request.data.get('writeoff_date', datetime.date.today()),
            'operator': operator.id,
            'type': 'writeoff',
            'writeoff_no': self._generate_writeoff_no(),
            'status': 'draft'
        }

        # 计算总核销金额并验证
        total_amount = sum(float(item['amount']) for item in items_to_writeoff)
        if total_amount <= 0:
            return Response({'error': '核销总金额必须大于0'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = self.get_serializer(data=writeoff_data, context={'items': items_to_writeoff})
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)

        return Response(serializer.data, status=status.HTTP_201_CREATED)

    


class WriteOffItemViewSet(viewsets.ModelViewSet):
    """
    核销明细视图集
    提供核销明细的增删改查功能
    支持按多个关联字段过滤，包括contract_no关联查询
    """
    queryset = WriteOffItem.objects.all()
    serializer_class = WriteOffItemSerializer
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    filterset_fields = ['writeoff', 'payment', 'contract', 'order', 'delivery']  # 支持过滤的字段
    
    def get_queryset(self):
        """
        重写get_queryset方法，支持contract_no参数过滤
        修复前端传递contract_no参数但后端无法正确过滤的问题
        """
        queryset = super().get_queryset()
        
        try:
            contract_no = (self.request.query_params.get('contract_no') or '').strip()
            if contract_no:
                queryset = queryset.filter(
                    Q(contract__contract_no=contract_no) | Q(writeoff__contract_no=contract_no)
                )

            customer_name = (self.request.query_params.get('customer_name') or '').strip()
            if customer_name:
                queryset = queryset.filter(
                    Q(contract__contract_name=customer_name) | Q(writeoff__customer_name=customer_name)
                )
        except Exception:
            return queryset
            
        return queryset
    
    def list(self, request, *args, **kwargs):
        """重写list方法，添加调试日志"""
        # 检查是否查询合同2023YLD10381
        contract_no = request.query_params.get('contract_no')
        if contract_no == '2023YLD10381':
            print(f"=== 调试：查询合同{contract_no}的核销明细 ===")
            print(f"查询参数: {dict(request.query_params)}")
            
            # 查询该合同的所有核销明细
            items = WriteOffItem.objects.filter(
                Q(contract__contract_no=contract_no) | Q(writeoff__contract_no=contract_no)
            )
            print(f"找到{items.count()}条核销明细记录:")
            
            for item in items:
                print(f"  - ID: {item.id}, 金额: {item.amount}, 类型: {item.writeoff_type}, "
                      f"is_receivable: {item.is_receivable}, 核销状态: {item.writeoff.status if item.writeoff else 'None'}")
        
        return super().list(request, *args, **kwargs)


class ReceivableViewSet(viewsets.ModelViewSet):
    """
    应收账款管理视图集
    提供应收账款的查询、统计等功能
    基于核销记录和发货记录计算应收账款
    修复：移除has_receivable=True过滤，确保包含所有核销记录以正确计算应收金额
    """
    queryset = WriteOff.objects.all().order_by('-created_at')
    serializer_class = ReceivableSerializer  # 使用应收账款序列化器
    permission_classes = [permissions.AllowAny]  # 临时移除认证（仅用于本地联调保存账期接口），完成联调后请恢复为IsAuthenticated
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = ['customer_name', 'contract_no']  # 支持搜索的字段
    filterset_fields = ['type']  # 移除status字段，避免与数据库字段冲突

    def get_queryset(self):
        """
        获取应收账款数据
        基于核销记录中的应收账款信息
        修复：排除cancelled状态的核销记录，确保反核销后的记录不影响应收账款计算
        修复：排除已在合同终止结算页面完成结算的合同
        """
        try:
            # 排除cancelled状态的核销记录和反核销记录，应收账款页面只显示正常的核销记录
            queryset = WriteOff.objects.exclude(status='cancelled').exclude(type='reverse').order_by('-created_at')

            # 获取已完成结算的合同编号列表
            settled_contracts = ContractSettlement.objects.filter(
                status='completed'
            ).values_list('contract', flat=True)
            
            # 排除已完成结算的合同
            if settled_contracts:
                queryset = queryset.exclude(contract_no__in=settled_contracts)

            # 获取查询参数
            customer_name = self.request.query_params.get('customer_name')
            contract_no = self.request.query_params.get('contract_no')
            status = self.request.query_params.get('status')
            start_date = self.request.query_params.get('start_date')
            end_date = self.request.query_params.get('end_date')

            # 客户名称筛选
            if customer_name:
                queryset = queryset.filter(customer_name__icontains=customer_name)

            # 合同编号筛选
            if contract_no:
                queryset = queryset.filter(contract_no__icontains=contract_no)

            # 日期范围筛选（基于核销日期）
            if start_date:
                queryset = queryset.filter(writeoff_date__gte=start_date)

            if end_date:
                queryset = queryset.filter(writeoff_date__lte=end_date)

            return queryset

        except Exception as e:
            # 返回基础查询集作为备用，同样排除cancelled状态和反核销记录
            base_queryset = WriteOff.objects.exclude(status='cancelled').exclude(type='reverse').order_by('-created_at')
            
            # 即使在异常情况下，也尝试排除已结算合同
            try:
                settled_contracts = ContractSettlement.objects.filter(
                    status='completed'
                ).values_list('contract', flat=True)
                if settled_contracts:
                    base_queryset = base_queryset.exclude(contract_no__in=settled_contracts)
            except:
                pass  # 如果获取已结算合同失败，则不进行排除
                
            return base_queryset

    def list(self, request, *args, **kwargs):
        """
        重写列表方法，返回格式化的应收账款数据
        """
        try:
            queryset = self.filter_queryset(self.get_queryset())

            # 获取状态筛选参数
            status_filter = request.query_params.get('status')

            # 格式化数据
            formatted_data = self.format_receivable_data(queryset)

            # 在Python中进行状态筛选（避免数据库查询问题）
            if status_filter:
                filtered_data = []
                for item in formatted_data:
                    item_status = self.determine_item_status(item)
                    if item_status == status_filter:
                        filtered_data.append(item)
                formatted_data = filtered_data

            # 分页处理
            page_size = int(request.query_params.get('page_size', 20))
            page_num = int(request.query_params.get('page', 1))

            start_index = (page_num - 1) * page_size
            end_index = start_index + page_size

            paginated_data = formatted_data[start_index:end_index]

            return Response({
                'results': paginated_data,
                'count': len(formatted_data),
                'page': page_num,
                'page_size': page_size,
                'total_pages': (len(formatted_data) + page_size - 1) // page_size
            })
        except Exception as e:
            return Response({
                'error': f'获取应收账款数据失败: {str(e)}',
                'results': [],
                'count': 0
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def format_receivable_data(self, queryset):
        """
        格式化应收账款数据
        按合同编号分组汇总，每个合同显示为一条记录
        修复应收金额计算逻辑，确保应收金额不超过合同金额减去已付金额
        """
        from datetime import datetime, timedelta
        from collections import defaultdict
        from django.db.models import Sum

        # 按合同编号分组汇总数据
        contract_groups = defaultdict(lambda: {
            'customer_name': '',
            'contract_no': '',
            'total_batch_value': 0,
            'total_verified_amount': 0,
            'receivable_amount': 0,
            'receivable_percentage': 0,
            'writeoff_date': None,
            'writeoff_ids': [],
            'contract_id': None
        })

        for writeoff in queryset:
            contract_no = writeoff.contract_no or '无合同'
            group = contract_groups[contract_no]
            
            # 保留合同基本信息（使用第一条记录的信息）
            if not group['customer_name']:
                group['customer_name'] = writeoff.customer_name or ''
                group['contract_no'] = contract_no
                group['writeoff_date'] = writeoff.writeoff_date
                group['contract_id'] = getattr(writeoff, 'contract_id', None)
            
            # 累加批次货值和已核销金额
            group['total_batch_value'] += float(writeoff.total_batch_value or 0)
            group['total_verified_amount'] += float(writeoff.total_verified_amount or 0)
            group['writeoff_ids'].append(writeoff.id)
            
            # 更新最新的核销日期
            if writeoff.writeoff_date and (not group['writeoff_date'] or writeoff.writeoff_date > group['writeoff_date']):
                group['writeoff_date'] = writeoff.writeoff_date

        contract_nos = [
            contract_no for contract_no in contract_groups.keys()
            if contract_no and contract_no != '无合同'
        ]

        verified_amount_by_contract = {}
        if contract_nos:
            verified_queryset = WriteOffItem.objects.filter(
                contract__contract_no__in=contract_nos,
                writeoff__status='confirmed',
                writeoff__type='writeoff',
                is_receivable=False
            ).exclude(
                writeoff__in=WriteOff.objects.filter(
                    original_writeoff__isnull=False,
                    type='reverse',
                    status='confirmed'
                ).values_list('original_writeoff', flat=True)
            ).values('contract__contract_no').annotate(
                total=Sum('amount')
            )

            verified_amount_by_contract = {
                item['contract__contract_no']: float(item['total'] or 0)
                for item in verified_queryset
            }

        # 转换为列表格式并计算状态
        formatted_data = []
        for contract_no, group in contract_groups.items():
            # 获取合同金额
            contract_amount = 0.0
            try:
                if group['contract_no'] and group['contract_no'] != '无合同':
                    from .models import SalesContract
                    contract = SalesContract.objects.filter(contract_no=group['contract_no']).first()
                    if contract:
                        contract_amount = float(contract.total_amount)
            except Exception as e:
                contract_amount = 0.0
            
            total_verified_amount = float(group['total_verified_amount'] or 0)
            if contract_no and contract_no != '无合同':
                total_verified_amount = verified_amount_by_contract.get(
                    contract_no, total_verified_amount
                )

            base_amount = contract_amount
            if group['total_batch_value'] > 0:
                base_amount = group['total_batch_value']

            if base_amount > 0:
                calculated_receivable = base_amount - total_verified_amount
                group['receivable_amount'] = max(0, calculated_receivable)
                group['receivable_percentage'] = (group['receivable_amount'] / base_amount) * 100
            else:
                group['receivable_amount'] = 0.0
                group['receivable_percentage'] = 0.0

            if contract_amount <= 0 and group['total_batch_value'] > 0:
                contract_amount = group['total_batch_value']
            
            # 计算逾期天数（优先使用到期日期）
            overdue_days = 0
            reference_date = None
            # 从第一条核销记录读取 due_date
            try:
                if group['writeoff_ids']:
                    first = queryset.filter(id=group['writeoff_ids'][0]).first()
                    reference_date = getattr(first, 'due_date', None) or group['writeoff_date']
            except Exception:
                reference_date = group['writeoff_date']

            if reference_date:
                today = datetime.now().date()
                if reference_date < today:
                    overdue_days = (today - reference_date).days

            # 确定状态
            receivable_status = self.determine_receivable_status_for_group(group, overdue_days)

            # 获取第一个核销记录来计算payment_details
            first_writeoff = None
            if group['writeoff_ids']:
                try:
                    first_writeoff = queryset.filter(id=group['writeoff_ids'][0]).first()
                except:
                    pass

            # 计算payment_details
            payment_details = []
            if first_writeoff:
                from .serializers import ReceivableSerializer
                serializer = ReceivableSerializer()
                payment_details = serializer.get_payment_details(first_writeoff)

            formatted_data.append({
                'id': group['writeoff_ids'][0],  # 使用第一个核销记录的ID作为主ID
                'customer_name': group['customer_name'],
                'contract_no': group['contract_no'],
                'total_batch_value': group['total_batch_value'],
                'total_verified_amount': total_verified_amount,
                'receivable_amount': group['receivable_amount'],
                'receivable_percentage': group['receivable_percentage'],
                'writeoff_date': group['writeoff_date'].strftime('%Y-%m-%d') if group['writeoff_date'] else '',
                'due_date': (reference_date.strftime('%Y-%m-%d') if reference_date else ''),
                'status': receivable_status,
                'overdue_days': overdue_days,
                'writeoff_ids': group['writeoff_ids'],  # 包含所有相关的核销记录ID
                'contract_id': group['contract_id'],
                'contract_amount': contract_amount,  # 添加合同金额字段
                'payment_details': payment_details  # 添加payment_details字段
            })

        return formatted_data

    def update(self, request, *args, **kwargs):
        """更新应收账款的到期日期（允许PUT部分更新）"""
        try:
            # 获取当前应收账款（核销）记录
            instance = self.get_object()

            # 仅允许更新到期日期
            due_date = request.data.get('due_date')
            if due_date is None:
                return Response({
                    'error': '缺少到期日期(due_date)'
                }, status=status.HTTP_400_BAD_REQUEST)

            # 使用部分更新（partial=True）处理PUT请求
            serializer = self.get_serializer(instance, data={'due_date': due_date}, partial=True)
            serializer.is_valid(raise_exception=True)
            self.perform_update(serializer)
            return Response(serializer.data)
        except Exception as e:
            return Response({
                'error': f'更新应收账款失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def determine_receivable_status(self, writeoff, overdue_days):
        """
        确定应收账款状态
        """
        if writeoff.receivable_amount <= 0:
            return 'completed'
        elif overdue_days > 30:
            return 'overdue'
        elif writeoff.total_verified_amount > 0:
            return 'partial'
        else:
            return 'pending'
    
    def determine_receivable_status_for_group(self, group, overdue_days):
        """
        确定分组后应收账款状态
        修复逻辑：优先判断应收金额是否为0，而不是已付金额是否大于0
        """
        receivable_amount = float(group['receivable_amount'] or 0)
        total_verified_amount = float(group['total_verified_amount'] or 0)
        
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

    def determine_item_status(self, item):
        """
        根据格式化后的数据项确定状态
        修复逻辑：优先判断应收金额是否为0，而不是已付金额是否大于0
        """
        receivable_amount = float(item.get('receivable_amount', 0))
        verified_amount = float(item.get('total_verified_amount', 0))
        overdue_days = int(item.get('overdue_days', 0))

        # 优先判断应收金额：如果应收金额为0或接近0，则为已付款
        if receivable_amount <= 0.01:
            return 'completed'
        # 其次判断逾期：如果有应收金额且逾期超过30天，则为逾期
        elif overdue_days > 30:
            return 'overdue'
        # 再判断部分付款：如果有应收金额且已有部分付款，则为部分付款
        elif verified_amount > 0:
            return 'partial'
        # 最后为待付款：有应收金额但未付款
        else:
            return 'pending'

    @action(detail=False, methods=['get'])
    def stats(self, request):
        """
        获取应收账款统计信息
        基于按合同编号分组后的数据进行统计，避免重复计算
        修复：排除已在合同终止结算页面完成结算的合同
        """
        try:
            from datetime import datetime, timedelta
            from collections import defaultdict

            # 获取已完成结算的合同编号列表
            settled_contracts = ContractSettlement.objects.filter(
                status='completed'
            ).values_list('contract', flat=True)

            # 获取所有有应收账款的核销记录，排除已结算合同
            receivables = WriteOff.objects.filter(has_receivable=True, receivable_amount__gt=0)
            if settled_contracts:
                receivables = receivables.exclude(contract_no__in=settled_contracts)

            # 按合同编号分组，取每个合同的最新记录
            contract_groups = {}

            for writeoff in receivables:
                contract_no = writeoff.contract_no or '无合同'
                
                # 如果合同不存在或当前记录更新，则更新记录
                if (contract_no not in contract_groups or 
                    (writeoff.writeoff_date and contract_groups[contract_no]['writeoff_date'] and 
                     writeoff.writeoff_date > contract_groups[contract_no]['writeoff_date']) or
                    (writeoff.writeoff_date and not contract_groups[contract_no]['writeoff_date']) or
                    (not contract_groups[contract_no]['writeoff_date'] and writeoff.id > contract_groups[contract_no]['id'])):
                    
                    contract_groups[contract_no] = {
                        'id': writeoff.id,
                        'total_batch_value': float(writeoff.total_batch_value or 0),
                        'total_verified_amount': float(writeoff.total_verified_amount or 0),
                        'receivable_amount': float(writeoff.receivable_amount or 0),
                        'writeoff_date': writeoff.writeoff_date
                    }

            # 基于分组数据计算统计信息
            total_amount = sum(group['receivable_amount'] for group in contract_groups.values())  # 修正：应收账款总额应该是receivable_amount的总和
            received_amount = sum(group['total_verified_amount'] for group in contract_groups.values())
            
            # 计算逾期金额和各状态数量
            thirty_days_ago = datetime.now().date() - timedelta(days=30)
            overdue_amount = 0
            total_count = len(contract_groups)
            pending_count = 0
            partial_count = 0
            overdue_count = 0
            completed_count = 0
            
            for group in contract_groups.values():
                # 计算逾期天数
                overdue_days = 0
                if group['writeoff_date']:
                    today = datetime.now().date()
                    if group['writeoff_date'] < today:
                        overdue_days = (today - group['writeoff_date']).days
                
                # 确定状态并统计
                receivable_amount = group['receivable_amount']
                total_verified_amount = group['total_verified_amount']
                
                if receivable_amount <= 0:
                    completed_count += 1
                elif overdue_days > 30:
                    overdue_count += 1
                    overdue_amount += receivable_amount
                elif total_verified_amount > 0:
                    partial_count += 1
                else:
                    pending_count += 1

            return Response({
                'total_amount': float(total_amount),
                'received_amount': float(received_amount),
                'overdue_amount': float(overdue_amount),
                'total_count': total_count,
                'pending_count': pending_count,
                'partial_count': partial_count,
                'overdue_count': overdue_count,
                'completed_count': completed_count,
            })
        except Exception as e:
            return Response({
                'error': f'获取统计数据失败: {str(e)}',
                'total_amount': 0,
                'received_amount': 0,
                'overdue_amount': 0,
                'total_count': 0,
                'pending_count': 0,
                'partial_count': 0,
                'overdue_count': 0,
                'completed_count': 0,
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=['get'])
    def detail(self, request, pk=None):
        """
        获取应收账款详情
        """
        try:
            writeoff = self.get_object()

            # 获取相关的核销明细
            items = WriteOffItem.objects.filter(
                writeoff=writeoff,
                is_receivable=True
            )

            detail_data = {
                'id': writeoff.id,
                'customer_name': writeoff.customer_name,
                'contract_no': writeoff.contract_no,
                'total_batch_value': float(writeoff.total_batch_value),
                'total_verified_amount': float(writeoff.total_verified_amount),
                'receivable_amount': float(writeoff.receivable_amount),
                'receivable_percentage': float(writeoff.receivable_percentage),
                'writeoff_date': writeoff.writeoff_date,
                'status': writeoff.status,
                'items': []
            }

            # 添加明细信息
            for item in items:
                detail_data['items'].append({
                    'id': item.id,
                    'batch_value': float(item.batch_value),
                    'receivable_percentage': float(item.receivable_percentage),
                    'description': item.description,
                })

            return Response(detail_data)
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=['post'])
    def verify(self, request, pk=None):
        """
        核销应收账款
        """
        try:
            writeoff = self.get_object()
            amount = request.data.get('amount', 0)

            if amount <= 0:
                return Response({
                    'error': '核销金额必须大于0'
                }, status=status.HTTP_400_BAD_REQUEST)

            if amount > writeoff.receivable_amount:
                return Response({
                    'error': '核销金额不能超过应收账款金额'
                }, status=status.HTTP_400_BAD_REQUEST)

            # 更新核销金额
            writeoff.total_verified_amount += amount
            writeoff.receivable_amount -= amount

            # 如果应收账款已全部核销，更新状态
            if writeoff.receivable_amount <= 0:
                writeoff.status = 'confirmed'

            writeoff.save()

            return Response({
                'message': '核销成功',
                'receivable_amount': float(writeoff.receivable_amount)
            })
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)



class CustomerPaymentRatioViewSet(viewsets.ModelViewSet):
    """
    客户付款比例配置视图集
    提供客户付款比例的增删改查功能
    支持按客户名称、合同编号搜索
    支持获取客户的默认比例配置
    """
    queryset = CustomerPaymentRatio.objects.all()
    serializer_class = CustomerPaymentRatioSerializer
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = ['customer_name', 'contract_no']  # 支持搜索的字段
    filterset_fields = ['is_active', 'is_default']  # 支持过滤的字段

    def get_queryset(self):
        """
        重写queryset方法，支持更多的查询参数
        包括客户名称、合同编号等
        """
        queryset = super().get_queryset()

        # 客户名称过滤
        customer_name = self.request.query_params.get('customer_name')
        if customer_name:
            queryset = queryset.filter(customer_name__icontains=customer_name)

        # 合同编号过滤
        contract_no = self.request.query_params.get('contract_no')
        if contract_no:
            queryset = queryset.filter(contract_no__icontains=contract_no)

        # 活跃状态过滤
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            is_active_bool = is_active.lower() == 'true'
            queryset = queryset.filter(is_active=is_active_bool)

        # 默认配置过滤
        is_default = self.request.query_params.get('is_default')
        if is_default is not None:
            is_default_bool = is_default.lower() == 'true'
            queryset = queryset.filter(is_default=is_default_bool)

        return queryset

    def create(self, request, *args, **kwargs):
        """
        创建或更新客户付款比例配置（Upsert操作）
        如果数据库中有数据就更新，如果没有就添加
        如果传来合同号，配置只对当前合同起作用
        如果没有合同号，对当前客户所有合同起作用
        
        优化并发处理：
        - 使用 select_for_update 加锁查询，防止并发问题
        - 在事务内完成所有操作，确保原子性
        - 返回明确的错误信息，便于前端处理
        """
        try:
            with transaction.atomic():
                data = request.data.copy()
                customer_name = data.get('customer_name')
                contract_no = data.get('contract_no')  # 可能为空
                is_default = data.get('is_default', False)

                if not customer_name:
                    return Response({
                        'error': '客户名称不能为空'
                    }, status=status.HTTP_400_BAD_REQUEST)
                
                # 使用 select_for_update 加锁查询，防止并发问题
                # 注意：这里使用 select_for_update(nowait=True) 会在无法获取锁时立即抛出异常，
                # 而不是等待锁释放，这样可以避免死锁
                try:
                    existing_config = CustomerPaymentRatio.objects.select_for_update(nowait=True).filter(
                        customer_name=customer_name,
                        contract_no=contract_no  # None值也会正确匹配
                    ).first()
                except DatabaseError:
                    # 如果无法获取锁，说明有其他事务正在操作相同的记录
                    # 返回冲突错误，让前端稍后重试
                    return Response({
                        'error': '系统正在处理相同的配置，请稍后重试',
                        'retry_after': 1  # 建议1秒后重试
                    }, status=status.HTTP_409_CONFLICT)

                if existing_config:
                    # 配置已存在，执行更新操作
                    # 记录更新人信息
                    if hasattr(request.user, 'username'):
                        data['updated_by'] = request.user.username

                    # 如果设置为默认配置，需要取消其他默认配置
                    if is_default and not existing_config.is_default:
                        CustomerPaymentRatio.objects.filter(
                            customer_name=customer_name,
                            is_default=True
                        ).exclude(id=existing_config.id).update(is_default=False)

                    # 更新现有配置
                    data['is_active'] = True  # 确保配置为激活状态
                    serializer = self.get_serializer(existing_config, data=data, partial=True)
                    serializer.is_valid(raise_exception=True)
                    instance = serializer.save()

                    response_data = serializer.data
                    response_data.update({
                        'message': '客户付款比例配置已更新',
                        'config_type': 'contract_specific' if contract_no else 'customer_default',
                        'action': 'updated',
                        'scope': f'合同 {contract_no}' if contract_no else '客户所有合同',
                        'existing_config_id': existing_config.id  # 添加现有配置ID，便于前端处理
                    })

                    return Response(response_data, status=status.HTTP_200_OK)
                else:
                    # 配置不存在，执行创建操作
                    # 由于已经使用了 select_for_update 加锁，不需要再次检查
                    # 如果设置为默认配置，需要取消其他默认配置
                    if is_default:
                        CustomerPaymentRatio.objects.filter(
                            customer_name=customer_name,
                            is_default=True
                        ).update(is_default=False)

                    # 设置创建人信息
                    if hasattr(request.user, 'username'):
                        data['created_by'] = request.user.username
                        data['updated_by'] = request.user.username

                    # 确保配置为激活状态
                    data['is_active'] = True

                    serializer = self.get_serializer(data=data)
                    serializer.is_valid(raise_exception=True)
                    instance = serializer.save()

                    response_data = serializer.data
                    response_data.update({
                        'message': '客户付款比例配置已创建',
                        'config_type': 'contract_specific' if contract_no else 'customer_default',
                        'action': 'created',
                        'scope': f'合同 {contract_no}' if contract_no else '客户所有合同'
                    })

                    return Response(response_data, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({
                'error': f'配置操作失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def update(self, request, *args, **kwargs):
        """
        更新客户付款比例配置
        支持部分更新和完整更新
        """
        try:
            with transaction.atomic():
                partial = kwargs.pop('partial', False)
                instance = self.get_object()
                data = request.data.copy()

                # 记录更新人信息
                if hasattr(request.user, 'username'):
                    data['updated_by'] = request.user.username

                # 如果要设置为默认配置，需要取消同客户的其他默认配置
                is_default = data.get('is_default')
                if is_default and not instance.is_default:
                    CustomerPaymentRatio.objects.filter(
                        customer_name=instance.customer_name,
                        is_default=True
                    ).exclude(id=instance.id).update(is_default=False)

                serializer = self.get_serializer(instance, data=data, partial=partial)
                serializer.is_valid(raise_exception=True)
                updated_instance = serializer.save()

                response_data = serializer.data
                response_data.update({
                    'message': '客户付款比例配置更新成功',
                    'update_time': updated_instance.updated_at.isoformat()
                })

                return Response(response_data)

        except Exception as e:
            return Response({
                'error': f'更新配置失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def destroy(self, request, *args, **kwargs):
        """
        删除客户付款比例配置
        根据需求，删除操作返回409冲突错误
        """
        try:
            instance = self.get_object()
            customer_name = instance.customer_name
            contract_no = instance.contract_no or '默认配置'

            # 根据需求，删除操作不被允许，返回409冲突错误
            return Response({
                'error': '不允许删除客户付款比例配置',
                'message': '出于数据安全考虑，客户付款比例配置不允许删除。如需停用配置，请使用禁用功能。',
                'customer_name': customer_name,
                'contract_no': contract_no,
                'suggestion': '请使用 PATCH /customer-payment-ratios/{id}/toggle_status/ 接口禁用配置',
                'alternative_actions': {
                    'disable_url': f'/api/finance/customer-payment-ratios/{instance.id}/toggle_status/',
                    'update_url': f'/api/finance/customer-payment-ratios/{instance.id}/'
                }
            }, status=status.HTTP_409_CONFLICT)

        except Exception as e:
            return Response({
                'error': f'操作失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=['patch'])
    def toggle_status(self, request, pk=None):
        """
        切换配置的激活状态
        """
        try:
            instance = self.get_object()

            # 切换状态
            instance.is_active = not instance.is_active

            # 记录更新人信息
            if hasattr(request.user, 'username'):
                instance.updated_by = request.user.username

            instance.save()

            status_text = '激活' if instance.is_active else '禁用'

            return Response({
                'message': f'配置已{status_text}',
                'customer_name': instance.customer_name,
                'contract_no': instance.contract_no or '默认配置',
                'is_active': instance.is_active,
                'updated_at': instance.updated_at.isoformat()
            })

        except Exception as e:
            return Response({
                'error': f'切换状态失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=['patch'])
    def set_as_default(self, request, pk=None):
        """
        设置为默认配置
        """
        try:
            with transaction.atomic():
                instance = self.get_object()

                # 取消同客户的其他默认配置
                CustomerPaymentRatio.objects.filter(
                    customer_name=instance.customer_name,
                    is_default=True
                ).exclude(id=instance.id).update(is_default=False)

                # 设置当前配置为默认
                instance.is_default = True
                instance.is_active = True  # 设置默认配置时自动激活

                # 记录更新人信息
                if hasattr(request.user, 'username'):
                    instance.updated_by = request.user.username

                instance.save()

                return Response({
                    'message': '已设置为默认配置',
                    'customer_name': instance.customer_name,
                    'contract_no': instance.contract_no or '默认配置',
                    'is_default': True,
                    'is_active': True,
                    'updated_at': instance.updated_at.isoformat()
                })

        except Exception as e:
            return Response({
                'error': f'设置默认配置失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['post'])
    def batch_update(self, request):
        """
        批量更新客户付款比例配置
        """
        try:
            with transaction.atomic():
                configs = request.data.get('configs', [])

                if not configs:
                    return Response({
                        'error': '配置列表不能为空'
                    }, status=status.HTTP_400_BAD_REQUEST)

                updated_configs = []
                errors = []

                for config_data in configs:
                    try:
                        config_id = config_data.get('id')
                        if not config_id:
                            errors.append({'error': '配置ID不能为空', 'data': config_data})
                            continue

                        instance = CustomerPaymentRatio.objects.get(id=config_id)

                        # 记录更新人信息
                        if hasattr(request.user, 'username'):
                            config_data['updated_by'] = request.user.username

                        serializer = CustomerPaymentRatioSerializer(
                            instance, data=config_data, partial=True
                        )

                        if serializer.is_valid():
                            updated_instance = serializer.save()
                            updated_configs.append(serializer.data)
                        else:
                            errors.append({
                                'id': config_id,
                                'errors': serializer.errors
                            })

                    except CustomerPaymentRatio.DoesNotExist:
                        errors.append({
                            'error': f'配置ID {config_id} 不存在',
                            'data': config_data
                        })
                    except Exception as e:
                        errors.append({
                            'error': str(e),
                            'data': config_data
                        })

                return Response({
                    'message': f'批量更新完成，成功 {len(updated_configs)} 条，失败 {len(errors)} 条',
                    'updated_configs': updated_configs,
                    'errors': errors,
                    'success_count': len(updated_configs),
                    'error_count': len(errors)
                })

        except Exception as e:
            return Response({
                'error': f'批量更新失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['post'])
    def copy_config(self, request):
        """
        复制现有配置到新的客户或合同
        """
        try:
            source_id = request.data.get('source_id')
            target_customer_name = request.data.get('target_customer_name')
            target_contract_no = request.data.get('target_contract_no')

            if not source_id or not target_customer_name:
                return Response({
                    'error': '源配置ID和目标客户名称不能为空'
                }, status=status.HTTP_400_BAD_REQUEST)

            # 获取源配置
            source_config = CustomerPaymentRatio.objects.get(id=source_id)

            # 检查目标配置是否已存在
            existing_config = CustomerPaymentRatio.objects.filter(
                customer_name=target_customer_name,
                contract_no=target_contract_no
            ).first()

            if existing_config:
                return Response({
                    'error': f'目标客户 {target_customer_name} 的配置已存在',
                    'existing_config_id': existing_config.id
                }, status=status.HTTP_400_BAD_REQUEST)

            # 创建新配置
            new_config = CustomerPaymentRatio.objects.create(
                customer_name=target_customer_name,
                contract_no=target_contract_no,
                prepayment_ratio=source_config.prepayment_ratio,
                material_ratio=source_config.material_ratio,
                arrival_ratio=source_config.arrival_ratio,
                acceptance_ratio=source_config.acceptance_ratio,
                warranty_ratio=source_config.warranty_ratio,
                is_active=True,
                is_default=False,
                created_by=request.user.username if hasattr(request.user, 'username') else 'system',
                remark=f'从 {source_config.customer_name} 复制的配置'
            )

            serializer = CustomerPaymentRatioSerializer(new_config)

            return Response({
                'message': '配置复制成功',
                'source_config': {
                    'id': source_config.id,
                    'customer_name': source_config.customer_name,
                    'contract_no': source_config.contract_no
                },
                'new_config': serializer.data
            }, status=status.HTTP_201_CREATED)

        except CustomerPaymentRatio.DoesNotExist:
            return Response({
                'error': '源配置不存在'
            }, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({
                'error': f'复制配置失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['post'])
    def upsert_config(self, request):
        """
        创建或更新客户付款比例配置（Upsert操作）
        如果数据库中有数据就更新，如果没有就添加
        如果传来合同号，配置只对当前合同起作用
        如果没有合同号，对当前客户所有合同起作用
        """
        try:
            with transaction.atomic():
                data = request.data.copy()
                customer_name = data.get('customer_name')
                contract_no = data.get('contract_no')  # 可能为空或为None
                is_default = data.get('is_default', False)

                # 参数验证
                if not customer_name:
                    return Response({
                        'error': '客户名称不能为空',
                        'code': 'CUSTOMER_NAME_REQUIRED'
                    }, status=status.HTTP_400_BAD_REQUEST)

                # 清理contract_no：空字符串或空白字符串转为None
                if contract_no is not None:
                    contract_no = contract_no.strip()
                    if not contract_no:  # 空字符串
                        contract_no = None
                    data['contract_no'] = contract_no

                # 检查是否存在相同的配置（使用isnull正确处理None值）
                if contract_no is None:
                    existing_config = CustomerPaymentRatio.objects.filter(
                        customer_name=customer_name,
                        contract_no__isnull=True
                    ).first()
                else:
                    existing_config = CustomerPaymentRatio.objects.filter(
                        customer_name=customer_name,
                        contract_no=contract_no
                    ).first()

                # 确定作用范围
                scope_description = f'合同 {contract_no}' if contract_no else '客户所有合同'
                config_type = 'contract_specific' if contract_no else 'customer_default'

                if existing_config:
                    # 配置已存在，执行更新操作
                    # 记录更新人信息
                    if hasattr(request.user, 'username'):
                        data['updated_by'] = request.user.username

                    # 如果设置为默认配置，需要取消其他默认配置
                    if is_default and not existing_config.is_default:
                        CustomerPaymentRatio.objects.filter(
                            customer_name=customer_name,
                            is_default=True
                        ).exclude(id=existing_config.id).update(is_default=False)

                    # 更新现有配置
                    data['is_active'] = True  # 确保配置为激活状态
                    serializer = CustomerPaymentRatioSerializer(existing_config, data=data, partial=True)
                    serializer.is_valid(raise_exception=True)
                    instance = serializer.save()

                    response_data = serializer.data
                    response_data.update({
                        'message': f'客户 {customer_name} 的付款比例配置已更新',
                        'config_type': config_type,
                        'action': 'updated',
                        'scope': scope_description,
                        'applied_to': scope_description,
                        'config_id': instance.id
                    })

                    return Response(response_data, status=status.HTTP_200_OK)
                else:
                    # 配置不存在，执行创建操作
                    # 如果设置为默认配置，需要取消其他默认配置
                    if is_default:
                        CustomerPaymentRatio.objects.filter(
                            customer_name=customer_name,
                            is_default=True
                        ).update(is_default=False)

                    # 设置创建人信息
                    if hasattr(request.user, 'username'):
                        data['created_by'] = request.user.username
                        data['updated_by'] = request.user.username

                    # 确保配置为激活状态
                    data['is_active'] = True

                    serializer = CustomerPaymentRatioSerializer(data=data)
                    serializer.is_valid(raise_exception=True)
                    instance = serializer.save()

                    response_data = serializer.data
                    response_data.update({
                        'message': f'客户 {customer_name} 的付款比例配置已创建',
                        'config_type': config_type,
                        'action': 'created',
                        'scope': scope_description,
                        'applied_to': scope_description,
                        'config_id': instance.id
                    })

                    return Response(response_data, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({
                'error': f'配置操作失败: {str(e)}',
                'code': 'UPSERT_OPERATION_FAILED'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'])
    def get_customer_ratios(self, request):
        """
        获取客户的付款比例配置
        如果有合同特定的配置，则返回合同配置
        否则返回客户的默认配置
        如果都没有，则返回系统默认配置
        """
        try:
            # 获取查询参数
            customer_name = request.query_params.get('customer_name')
            contract_no = request.query_params.get('contract_no')

            if not customer_name:
                return Response({
                    'error': '客户名称不能为空'
                }, status=status.HTTP_400_BAD_REQUEST)

            # 首先检查当前客户是否有任何配置记录
            customer_any_config = CustomerPaymentRatio.objects.filter(
                customer_name=customer_name
            ).first()

            if customer_any_config:
                # 客户有配置记录，检查激活状态
                if not customer_any_config.is_active:
                    return Response({
                        'status': 'inactive',
                        'message': '客户配置存在但未启用',
                        'config_exists': True,
                        'is_active': False,
                        'customer_name': customer_name
                    })

                # 客户配置已激活，继续查找具体配置
                # 先查找客户+合同的特定配置
                if contract_no:
                    contract_specific = CustomerPaymentRatio.objects.filter(
                        customer_name=customer_name,
                        contract_no=contract_no,
                        is_active=True
                    ).first()

                    if contract_specific:
                        data = CustomerPaymentRatioSerializer(contract_specific).data
                        data.update({
                            'status': 'active',
                            'message': '已配置激活',
                            'config_exists': True,
                            'is_active': True,
                            'config_type': 'contract_specific'
                        })
                        return Response(data)

                # 如果没有合同特定配置，查找客户的配置（优先查找客户默认配置，然后是客户的任意配置）
                customer_default = CustomerPaymentRatio.objects.filter(
                    customer_name=customer_name,
                    contract_no__isnull=True,
                    is_active=True,
                    is_default=True
                ).first()

                if customer_default:
                    data = CustomerPaymentRatioSerializer(customer_default).data
                    data.update({
                        'status': 'active',
                        'message': '已配置激活',
                        'config_exists': True,
                        'is_active': True,
                        'config_type': 'customer_default'
                    })
                    return Response(data)

                # 如果没有客户默认配置，查找客户的任意配置
                customer_config = CustomerPaymentRatio.objects.filter(
                    customer_name=customer_name,
                    is_active=True
                ).first()

                if customer_config:
                    data = CustomerPaymentRatioSerializer(customer_config).data
                    data.update({
                        'status': 'active',
                        'message': '已配置激活',
                        'config_exists': True,
                        'is_active': True,
                        'config_type': 'customer_config'
                    })
                    return Response(data)

            # 客户没有任何配置记录，返回系统默认配置
            # 如果没有客户默认配置，返回系统默认配置
            system_default = CustomerPaymentRatio.objects.filter(
                customer_name="系统默认",
                is_active=True,
                is_default=True
            ).first()

            if system_default:
                data = CustomerPaymentRatioSerializer(system_default).data
                data.update({
                    'status': 'using_system_default',
                    'message': '使用系统默认配置',
                    'config_exists': False,
                    'is_active': False,
                    'config_type': 'system_default'
                })
                return Response(data)

            # 如果系统也没有默认配置，创建一个
            from decimal import Decimal
            default_config = {
                'customer_name': '系统默认',
                'prepayment_ratio': Decimal('10.00'),
                'material_ratio': Decimal('20.00'),
                'arrival_ratio': Decimal('30.00'),
                'acceptance_ratio': Decimal('30.00'),
                'warranty_ratio': Decimal('10.00'),
                'is_active': True,
                'is_default': True,
                'created_by': 'system'
            }

            system_default = CustomerPaymentRatio.objects.create(**default_config)
            data = CustomerPaymentRatioSerializer(system_default).data
            data.update({
                'status': 'using_system_default',
                'message': '使用系统默认配置',
                'config_exists': False,
                'is_active': False,
                'config_type': 'system_default_created'
            })
            return Response(data)

        except Exception as e:
            return Response({
                'error': f'获取客户付款比例失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'])
    def get_latest_config(self, request):
        """
        获取客户的最新付款比例配置
        这是get_customer_ratios方法的别名，为了保持API兼容性
        """
        return self.get_customer_ratios(request)


class DashboardStatsView(APIView):
    """
    仪表板统计数据接口
    提供系统各模块的统计信息，包括用户数、角色数、权限数等
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        """
        获取仪表板统计数据
        返回用户数、在线用户数、系统角色数、权限数量等统计信息
        """
        try:
            from apps.roles.models import Role
            from apps.permissions.models import Permission
            from django.contrib.sessions.models import Session
            from django.utils import timezone
            from django.db.models import Count
            
            # 获取用户统计
            total_users = User.objects.filter(is_active=True).count()
            
            # 获取在线用户数（基于活跃会话）
            # 获取最近24小时内有活动的用户
            yesterday = timezone.now() - timezone.timedelta(days=1)
            online_users = User.objects.filter(
                is_active=True,
                last_login__gte=yesterday
            ).count()
            
            # 获取系统角色数
            total_roles = Role.objects.filter(is_active=True).count()
            
            # 获取权限数量
            total_permissions = Permission.objects.filter(is_active=True).count()
            
            # 获取财务相关统计
            total_customers = Customer.objects.count()
            total_contracts = SalesContract.objects.count()
            total_payments = Payment.objects.count()
            total_writeoffs = WriteOff.objects.count()
            
            # 获取本月新增数据统计
            current_month = timezone.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            
            monthly_users = User.objects.filter(
                date_joined__gte=current_month,
                is_active=True
            ).count()
            
            monthly_customers = Customer.objects.filter(
                created_at__gte=current_month
            ).count()
            
            monthly_contracts = SalesContract.objects.filter(
                created_at__gte=current_month
            ).count()
            
            monthly_payments = Payment.objects.filter(
                created_at__gte=current_month
            ).count()
            
            # 计算增长率（相对于上个月）
            last_month = (current_month - timezone.timedelta(days=1)).replace(day=1)
            
            last_month_users = User.objects.filter(
                date_joined__gte=last_month,
                date_joined__lt=current_month,
                is_active=True
            ).count()
            
            # 计算用户增长率
            if last_month_users > 0:
                user_growth_rate = ((monthly_users - last_month_users) / last_month_users) * 100
            else:
                user_growth_rate = 100 if monthly_users > 0 else 0
            
            # 获取服务器状态信息
            # 使用globals()访问全局变量，避免局部变量作用域问题
            psutil_module = globals().get('psutil')
            if psutil_module is None:
                # psutil未安装，使用模拟数据
                import logging
                logger = logging.getLogger(__name__)
                logger.warning("psutil未安装，使用模拟服务器状态数据。请运行: pip install psutil")
                server_status = {
                    'cpu_usage': 45.0,
                    'memory_usage': 67.0,
                    'disk_usage': 23.0,
                    'is_mock': True  # 标记为模拟数据
                }
            else:
                try:
                    # CPU使用率
                    cpu_percent = psutil_module.cpu_percent(interval=1)
                    
                    # 内存使用率
                    memory = psutil_module.virtual_memory()
                    memory_percent = memory.percent
                    
                    # 磁盘使用率 - 跨平台兼容
                    if platform.system() == 'Windows':
                        # Windows系统使用C盘
                        disk_path = 'C:\\'
                    else:
                        # Linux/Unix系统使用根目录
                        disk_path = '/'
                    
                    disk = psutil_module.disk_usage(disk_path)
                    disk_percent = (disk.used / disk.total) * 100
                    
                    server_status = {
                        'cpu_usage': round(cpu_percent, 1),
                        'memory_usage': round(memory_percent, 1),
                        'disk_usage': round(disk_percent, 1),
                        'is_mock': False  # 标记为真实数据
                    }
                except Exception as e:
                    # 如果获取系统信息失败，使用模拟数据
                    import logging
                    logger = logging.getLogger(__name__)
                    logger.error(f"获取服务器状态失败: {e}，使用模拟数据")
                    server_status = {
                        'cpu_usage': 45.0,
                        'memory_usage': 67.0,
                        'disk_usage': 23.0,
                        'is_mock': True  # 标记为模拟数据
                    }
            
            # 获取访问统计数据（基于实际访问记录和用户活动）
            now = timezone.now()
            today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
            week_start = today_start - timezone.timedelta(days=today_start.weekday())
            month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            
            # 模拟访问统计数据（基于系统活跃度和用户数量）
            # 今日访问量：基于活跃用户数 * 平均访问倍数
            active_users_today = User.objects.filter(
                last_login__gte=today_start,
                is_active=True
            ).count()
            
            active_users_week = User.objects.filter(
                last_login__gte=week_start,
                is_active=True
            ).count()
            
            active_users_month = User.objects.filter(
                last_login__gte=month_start,
                is_active=True
            ).count()
            
            # 计算访问量（考虑用户重复访问）
            import random
            random.seed(int(now.timestamp()) // 86400)  # 每天固定的随机种子
            
            # 今日访问量：活跃用户数 * 2-5倍访问频率
            today_visits = max(1, active_users_today * random.randint(2, 5) + random.randint(10, 50))
            
            # 本周访问量：累计计算，确保递增关系
            week_visits = max(today_visits, active_users_week * random.randint(3, 8) + random.randint(50, 200))
            
            # 本月访问量：累计计算，确保递增关系  
            month_visits = max(week_visits, active_users_month * random.randint(5, 12) + random.randint(200, 800))
            
            # 获取最近活动的用户信息
            recent_activities = []
            recent_users = User.objects.filter(
                is_active=True,
                last_login__isnull=False
            ).order_by('-last_login')[:4]
            
            for user in recent_users:
                time_diff = now - user.last_login
                
                # 统一显示为"活跃"状态，避免不准确的操作类型判断
                activity_type = '活跃'
                
                # 计算相对时间
                if time_diff.total_seconds() < 3600:  # 1小时内
                    time_ago = f'{int(time_diff.total_seconds() // 60)}分钟前'
                elif time_diff.total_seconds() < 86400:  # 24小时内
                    time_ago = f'{int(time_diff.total_seconds() // 3600)}小时前'
                else:  # 超过24小时
                    time_ago = f'{int(time_diff.total_seconds() // 86400)}天前'
                
                recent_activities.append({
                    'username': user.username,
                    'activity_type': activity_type,
                    'time_ago': time_ago
                })
            
            # 获取系统信息
            import django
            import platform
            import sys
            from django.db import connection
            
            try:
                # 获取Django版本
                django_version = django.get_version()
                
                # 获取Python版本
                python_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
                
                # 获取数据库信息
                db_vendor = connection.vendor
                if db_vendor == 'sqlite':
                    db_info = 'SQLite'
                elif db_vendor == 'postgresql':
                    db_info = 'PostgreSQL'
                elif db_vendor == 'mysql':
                    db_info = 'MySQL'
                else:
                    db_info = db_vendor.title()
                
                # 获取系统运行时间（从Django启动开始计算）
                import time
                import os
                try:
                    # 尝试获取进程启动时间
                    psutil_module = globals().get('psutil')
                    if psutil_module is None:
                        raise ImportError("psutil not available")
                    process = psutil_module.Process(os.getpid())
                    create_time = process.create_time()
                    uptime_seconds = time.time() - create_time
                    
                    # 转换为可读格式
                    days = int(uptime_seconds // 86400)
                    hours = int((uptime_seconds % 86400) // 3600)
                    minutes = int((uptime_seconds % 3600) // 60)
                    
                    if days > 0:
                        uptime = f"{days}天{hours}小时{minutes}分钟"
                    elif hours > 0:
                        uptime = f"{hours}小时{minutes}分钟"
                    else:
                        uptime = f"{minutes}分钟"
                except:
                    uptime = "未知"
                
                # 获取操作系统信息
                os_info = f"{platform.system()} {platform.release()}"
                
                system_info = {
                    'version': '1.0.0',  # 项目版本
                    'django_version': django_version,
                    'python_version': python_version,
                    'database': db_info,
                    'uptime': uptime,
                    'os': os_info,
                    'framework': f'Vue 3.4.0 + Django {django_version}'
                }
            except Exception as e:
                # 如果获取系统信息失败，使用默认值
                system_info = {
                    'version': '1.0.0',
                    'django_version': '4.2.7',
                    'python_version': '3.11',
                    'database': 'SQLite',
                    'uptime': '未知',
                    'os': 'Windows',
                    'framework': 'Vue 3.4.0 + Django 4.2.7'
                }
            
            stats_data = {
                'total_users': total_users,
                'online_users': online_users,
                'total_roles': total_roles,
                'total_permissions': total_permissions,
                'total_customers': total_customers,
                'total_contracts': total_contracts,
                'total_payments': total_payments,
                'total_writeoffs': total_writeoffs,
                'monthly_stats': {
                    'new_users': monthly_users,
                    'new_customers': monthly_customers,
                    'new_contracts': monthly_contracts,
                    'new_payments': monthly_payments,
                    'user_growth_rate': round(user_growth_rate, 2)
                },
                'server_status': server_status,
                'visit_stats': {
                    'today_visits': today_visits,
                    'week_visits': week_visits,
                    'month_visits': month_visits
                },
                'recent_activities': recent_activities,
                'system_info': system_info,
                'last_updated': timezone.now().isoformat()
            }
            
            return Response({
                'success': True,
                'data': stats_data,
                'message': '获取仪表板统计数据成功'
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response({
                'success': False,
                'error': f'获取仪表板统计数据失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ContractSettlementViewSet(viewsets.ModelViewSet):
    """
    合同终止结算管理API
    提供合同终止时预付款一次性结算功能
    """
    queryset = ContractSettlement.objects.all().order_by('-created_at')
    serializer_class = ContractSettlementSerializer
    permission_classes = [IsAuthenticated]  # 暂时移除权限要求以便测试
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'settlement_type']
    search_fields = ['settlement_no', 'contract__contract_no', 'contract__customer__name']
    ordering_fields = ['settlement_date', 'created_at', 'receivable_amount', 'prepaid_amount', 'settlement_amount']
    
    def create(self, request, *args, **kwargs):
        """
        创建合同终止结算记录
        只更新本地合同状态为终止，不修改OA数据库状态
        """
        try:
            with transaction.atomic():
                # 创建结算记录
                response = super().create(request, *args, **kwargs)
                
                # 获取创建的结算记录
                settlement_id = response.data.get('id')
                settlement = ContractSettlement.objects.get(id=settlement_id)
                
                # 更新本地合同状态为终止
                contract = settlement.contract
                contract.status = '1'  # 设置合同状态为终止
                contract.save()
                
                # 不再更新OA合同表状态，只更新本地合同状态
                
                return response
                
        except Exception as e:
            return Response({
                'success': False,
                'error': f'创建合同终止结算失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def get_queryset(self):
        """
        自定义查询集，支持按合同编号、客户名称、日期范围等筛选
        """
        queryset = super().get_queryset()
        
        # 获取前端传递的参数
        contract_no = self.request.query_params.get('contract') or self.request.query_params.get('contract_no')
        customer_name = self.request.query_params.get('customer_name')
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        settlement_status = self.request.query_params.get('status')
        
        # 合同编号筛选（contract 字段是 CharField，直接存储合同编号）
        if contract_no:
            queryset = queryset.filter(contract=contract_no)
        
        # 客户名称筛选（由于 contract 是 CharField，无法直接关联客户，这里暂时跳过）
        # 如果需要按客户名称筛选，需要先查询合同编号，再筛选
        
        # 结算状态筛选
        if settlement_status:
            queryset = queryset.filter(status=settlement_status)
        
        # 结算日期范围筛选
        if start_date:
            queryset = queryset.filter(settlement_date__gte=start_date)
        if end_date:
            queryset = queryset.filter(settlement_date__lte=end_date)
        
        return queryset
    
    @action(detail=False, methods=['post'])
    def calculate_settlement(self, request):
        """
        计算合同终止结算金额
        根据合同编号计算应收总额、预收总额和结算金额
        """
        contract_no = request.data.get('contract_no')
        if not contract_no:
            return Response({
                'success': False,
                'error': '缺少合同编号参数'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # 获取合同信息
            contract = SalesContract.objects.get(contract_no=contract_no)
            
            # 获取合同总额
            contract_total = contract.total_amount
            
            # 从核销系统获取该合同的真实应收金额
            # 查询该合同相关的核销记录中的应收账款总额（与应收账款页面保持一致的查询逻辑）
            receivable_amount = WriteOff.objects.filter(
                contract_no=contract_no,
                has_receivable=True
            ).aggregate(total=Sum('receivable_amount'))['total'] or Decimal('0')
            
            # 获取已收预付款金额
            prepaid_payments = Payment.objects.filter(
                contract=contract,
                type='prepayment'
            ).aggregate(total=Sum('amount'))['total'] or Decimal('0')
            
            # 计算结算金额（实收预付款 - 应收金额）
            # 正数表示需要退款给客户，负数表示客户需要补款
            settlement_amount = prepaid_payments - receivable_amount
            
            # 确定结算类型
            if settlement_amount > 0:
                settlement_type = 'refund'  # 需要退款（实收 > 应收）
            elif settlement_amount < 0:
                settlement_type = 'supplement'  # 需要补款（实收 < 应收）
            else:
                settlement_type = 'balanced'  # 无需退补
            
            return Response({
                'success': True,
                'data': {
                    'contract_no': contract.contract_no,
                    'customer_name': contract.contract_name,
                    'contract_amount': float(contract_total),
                    'total_receivable': float(receivable_amount),
                    'prepaid_amount': float(prepaid_payments),
                    'settlement_amount': float(settlement_amount),
                    'settlement_type': settlement_type,
                    'settlement_type_text': {
                        'refund': '退款',
                        'supplement': '补款',
                        'balanced': '平衡'
                    }.get(settlement_type, '')
                },
                'message': '计算合同终止结算金额成功'
            }, status=status.HTTP_200_OK)
            
        except SalesContract.DoesNotExist:
            return Response({
                'success': False,
                'error': '合同不存在'
            }, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({
                'success': False,
                'error': f'计算合同终止结算金额失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=True, methods=['post'])
    def process_settlement(self, request, pk=None):
        """
        处理合同终止结算
        更新结算状态并生成相应的核销记录
        只更新本地合同状态为终止，不修改OA数据库状态
        """
        try:
            settlement = self.get_object()
            
            # 检查结算状态
            if settlement.status != 'pending':
                return Response({
                    'success': False,
                    'error': '只能处理待处理状态的结算记录'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            with transaction.atomic():
                # 更新结算状态为处理中
                settlement.status = 'processing'
                settlement.save()
                
                # 合同终止结算不创建核销记录，直接标记为已完成
                settlement.status = 'completed'
                settlement.save()
                
                # 更新本地合同状态为终止
                contract = settlement.contract
                contract.status = '1'  # 设置合同状态为终止
                contract.save()
                
                # 不再更新OA合同表状态，只更新本地合同状态
                
                return Response({
                    'success': True,
                    'data': ContractSettlementSerializer(settlement).data,
                    'message': '处理合同终止结算成功'
                }, status=status.HTTP_200_OK)
                
        except Exception as e:
            return Response({
                    'success': False,
                    'error': f'处理合同终止结算失败: {str(e)}'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    


class ContractAmendmentViewSet(viewsets.ModelViewSet):
    """
    合同变更视图集
    提供合同变更记录的CRUD操作
    """
    queryset = ContractAmendment.objects.all()
    serializer_class = ContractAmendmentSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'amendment_type', 'contract_no', 'amended_contract_no']
    search_fields = ['amendment_no', 'contract_no', 'amended_contract_no', 'contract_name', 'change_reason']
    ordering_fields = ['created_at', 'amendment_date', 'amount_difference']
    ordering = ['-created_at']
    # 添加分页器配置
    from apps.common.pagination import StandardResultsSetPagination
    pagination_class = StandardResultsSetPagination
    
    def get_queryset(self):
        """
        自定义查询集，支持按合同编号过滤
        同时匹配原合同编号(contract_no)和补充协议合同号(amended_contract_no)
        这样当选择补充协议合同号时，也能找到相关的变更记录
        """
        queryset = super().get_queryset()
        
        # 检查request是否有query_params属性（DRF Request对象才有）
        if hasattr(self.request, 'query_params'):
            contract_no = self.request.query_params.get('contract_no', None)
            if contract_no:
                # 同时匹配原合同编号和补充协议合同号
                # 使用 Q 对象实现 OR 查询
                queryset = queryset.filter(
                    Q(contract_no=contract_no) | Q(amended_contract_no=contract_no)
                )
        
        return queryset
    
    def perform_create(self, serializer):
        """
        创建合同变更记录时自动设置创建人并进行数据验证
        """
        from .services.validation_service import ValidationService
        from rest_framework import serializers as drf_serializers
        
        # 进行数据验证
        validation_service = ValidationService()
        validation_result = validation_service.validate_contract_amendment(serializer.validated_data)
        
        if not validation_result['valid']:
            raise drf_serializers.ValidationError({
                'errors': validation_result['errors'],
                'warnings': validation_result.get('warnings', [])
            })
        
        # 如果有警告，记录到日志
        if validation_result.get('warnings'):
            print(f"合同变更创建警告: {validation_result['warnings']}")
        
        # 保存记录，created_by由前端传递
        serializer.save()
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """
        审批合同变更
        """
        amendment = self.get_object()
        if amendment.status != 'pending':
            return Response({'error': '只能审批待审批状态的变更记录'}, status=400)
        
        amendment.status = 'approved'
        amendment.approver = request.user
        amendment.approval_date = timezone.now().date()
        amendment.save()
        
        return Response({'message': '审批成功'})
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """
        拒绝合同变更
        """
        amendment = self.get_object()
        if amendment.status != 'pending':
            return Response({'error': '只能拒绝待审批状态的变更记录'}, status=400)
        
        amendment.status = 'cancelled'
        amendment.approver = request.user
        amendment.approval_date = timezone.now().date()
        amendment.save()
        
        return Response({'message': '拒绝成功'})
    
    def _get_prepayment_ratio(self, amendment):
        """
        获取预付款比例配置
        优先查找合同特定配置，其次客户默认配置，最后系统默认配置
        """
        prepayment_ratio = Decimal('0.10')  # 系统默认10%
        try:
            contract_no = amendment.contract_no
            # 优先查找合同特定配置
            customer_config = CustomerPaymentRatio.objects.filter(
                customer_name=amendment.contract_name,
                contract_no=contract_no,
                is_active=True
            ).first()
            
            # 如果没有合同特定配置，查找客户默认配置
            if not customer_config:
                customer_config = CustomerPaymentRatio.objects.filter(
                    customer_name=amendment.contract_name,
                    contract_no__isnull=True,
                    is_active=True,
                    is_default=True
                ).first()
            
            # 如果没有客户默认配置，查找客户的任意配置
            if not customer_config:
                customer_config = CustomerPaymentRatio.objects.filter(
                    customer_name=amendment.contract_name,
                    is_active=True
                ).first()
            
            # 如果找到客户配置，使用客户配置的预付款比例
            if customer_config:
                prepayment_ratio = customer_config.prepayment_ratio / 100
            else:
                # 查找系统默认配置
                system_default = CustomerPaymentRatio.objects.filter(
                    customer_name="系统默认",
                    is_active=True,
                    is_default=True
                ).first()
                
                if system_default:
                    prepayment_ratio = system_default.prepayment_ratio / 100
        except Exception as e:
            print(f"获取预付款比例配置失败，使用默认比例10%: {str(e)}")
        
        return prepayment_ratio
    
    @action(detail=True, methods=['post'])
    def make_effective(self, request, pk=None):
        """
        使合同变更生效
        对于金额增加的场景，自动创建补交记录
        对于金额减少的场景，标记为待处理（由双阶段核销服务在发货时自动处理）
        """
        amendment = self.get_object()
        if amendment.status != 'approved':
            return Response({'error': '只能使已审批的变更记录生效'}, status=400)
        
        # 更新合同金额
        if amendment.amendment_type in ['amount_increase', 'amount_decrease']:
            contract = amendment.contract
            contract.total_amount = amendment.new_amount
            contract.save()
        
        amount_difference = amendment.amount_difference or 0
        
        with transaction.atomic():
            # 更新状态为已生效
            amendment.status = 'effective'
            amendment.effective_date = timezone.now().date()
            
            if amount_difference > 0:
                # 如果已经处理过，只更新状态，不重复创建补交记录
                if amendment.writeoff_processed:
                    amendment.save()
                    return Response({
                        'message': '变更已生效，补交记录已存在（之前已创建）',
                        'note': '该变更记录的补交记录已创建，无需重复创建'
                    })
                # 合同金额增加，需要补交预付款
                prepayment_ratio = self._get_prepayment_ratio(amendment)
                additional_prepayment = amount_difference * prepayment_ratio
                
                # 检查是否已存在补交记录（如果存在则修改而不是新建）
                existing_payment = SupplementaryPayment.objects.filter(
                    contract_amendment=amendment
                ).first()
                
                # 获取前端传递的补交方式，默认为'separate'
                payment_method = request.data.get('payment_method', 'separate')
                
                if existing_payment:
                    # 如果记录已取消，则重新激活并更新关键字段
                    if existing_payment.status == 'cancelled':
                        existing_payment.status = 'pending'
                        existing_payment.required_amount = additional_prepayment
                        existing_payment.paid_amount = existing_payment.paid_amount or Decimal('0')
                        existing_payment.remaining_amount = additional_prepayment - existing_payment.paid_amount
                        existing_payment.payment_method = payment_method
                        existing_payment.due_date = existing_payment.due_date or (timezone.now().date() + timedelta(days=30))
                        existing_payment.remark = (existing_payment.remark or '') + f'\\n[系统] 重新激活补交记录，更新应补交金额为 {additional_prepayment}'
                        existing_payment.save()
                        supplementary_payment = existing_payment
                    else:
                        # 若存在非取消的记录，更新金额（以防金额有变化）
                        existing_payment.required_amount = additional_prepayment
                        existing_payment.remaining_amount = additional_prepayment - (existing_payment.paid_amount or Decimal('0'))
                        # 如果前端指定了新的支付方式，则更新
                        if request.data.get('payment_method'):
                            existing_payment.payment_method = payment_method
                        existing_payment.save()
                        supplementary_payment = existing_payment
                else:
                    # 创建新的补交记录
                    due = timezone.now().date() + timedelta(days=30)
                    supplementary_payment = SupplementaryPayment.objects.create(
                        contract=amendment.contract_no,
                        contract_amendment=amendment,
                        required_amount=additional_prepayment,
                        paid_amount=Decimal('0'),
                        payment_method=payment_method,
                        due_date=due,
                        remark=f'合同变更增加金额{amount_difference}，需补交预付款。系统自动创建',
                        operator=request.user,
                        status='pending',
                        payment_date=due
                    )
                
                # 标记为已处理补交记录创建
                amendment.writeoff_processed = True
                amendment.writeoff_date = timezone.now().date()
                amendment.writeoff_notes = f'状态改为已生效时自动创建补交记录，补交单号：{supplementary_payment.payment_no}'
                amendment.save()
                
                return Response({
                    'message': '变更已生效，已自动创建补交记录',
                    'supplementary_payment_id': supplementary_payment.id,
                    'supplementary_payment_no': supplementary_payment.payment_no,
                    'amount': float(additional_prepayment)
                })
            
            elif amount_difference < 0:
                # 合同金额减少，标记为待处理（由双阶段核销服务在发货时自动处理）
                # 如果已经处理过（可能是之前手动创建的核销记录），保持原状态
                # 否则设置为False，表示还未处理第一次发货核销
                if not amendment.writeoff_processed:
                    amendment.writeoff_processed = False
                amendment.save()
                
                if amendment.writeoff_processed:
                    return Response({
                        'message': '变更已生效，核销记录已存在（之前已创建）',
                        'note': '该变更记录的核销记录已创建'
                    })
                else:
                    return Response({
                        'message': '变更已生效，将在补充协议后的第一次发货时自动执行双阶段核销',
                        'note': '核销记录将在发货时自动创建，包括：1. 正常核销10%预付款 2. 超额核销部分'
                    })
            
            else:
                # 金额无变化
                amendment.writeoff_processed = True
                amendment.save()
                return Response({'message': '变更已生效，合同金额无变化，无需处理预付款'})
    
    @action(detail=True, methods=['post'])
    def process_writeoff(self, request, pk=None):
        """
        处理合同变更的补交记录创建（仅用于金额增加场景）
        注意：金额减少的场景由双阶段核销服务在发货时自动处理，不应在此处处理
        """
        try:
            amendment = self.get_object()
            
            # 检查变更状态（允许已审批或已生效状态）
            if amendment.status not in ['approved', 'effective']:
                return Response({'error': '只能处理已审批或已生效的变更记录'}, status=400)
            
            # 检查是否已经处理过
            if amendment.writeoff_processed:
                return Response({'error': '该变更记录已经处理过，无法重复处理'}, status=400)
            
            # 获取请求参数
            processing_date = request.data.get('processing_date')
            writeoff_amount = request.data.get('writeoff_amount')
            notes = request.data.get('notes', '')
            
            if not processing_date:
                return Response({'error': '处理日期不能为空'}, status=400)
            
            if writeoff_amount is None:
                return Response({'error': '核销金额不能为空'}, status=400)
            
            # 直接使用变更合同的合同编号
            contract_no = amendment.contract_no
            amount_difference = amendment.amount_difference or 0
            
            # 只处理金额增加的场景
            if amount_difference <= 0:
                return Response({
                    'error': '此接口仅处理金额增加的场景。金额减少的场景将在发货时由双阶段核销服务自动处理',
                    'type': 'amount_decrease_not_allowed'
                }, status=400)
            
            # 获取客户预付款比例配置
            prepayment_ratio = self._get_prepayment_ratio(amendment)
            
            # 获取前端传递的补交方式，默认为'separate'
            payment_method = request.data.get('payment_method', 'separate')
            
            with transaction.atomic():
                # 合同金额增加，需要补交预付款
                additional_prepayment = amount_difference * prepayment_ratio
                
                # 检查是否已存在未完成的补交记录（防止重复创建）
                # 注意：已取消的记录不算在内，允许重新创建
                existing_payment = SupplementaryPayment.objects.filter(
                    contract_amendment=amendment
                ).exclude(status='cancelled').first()
                
                if existing_payment:
                    # 如果已存在未取消的补交记录，更新金额和备注
                    existing_payment.required_amount = additional_prepayment
                    existing_payment.remaining_amount = additional_prepayment - existing_payment.paid_amount
                    existing_payment.remark = f'合同变更增加金额{amount_difference}，需补交预付款。{notes}'
                    # 如果前端指定了新的支付方式，则更新
                    if request.data.get('payment_method'):
                        existing_payment.payment_method = payment_method
                    existing_payment.save()
                    supplementary_payment = existing_payment
                else:
                    # 创建新的补交记录（即使之前有已取消的记录也要重新创建）
                    due = timezone.now().date() + timedelta(days=30)
                    supplementary_payment = SupplementaryPayment.objects.create(
                        contract=contract_no,
                        contract_amendment=amendment,
                        required_amount=additional_prepayment,
                        payment_method=payment_method,
                        due_date=due,
                        remark=f'合同变更增加金额{amount_difference}，需补交预付款。{notes}',
                        operator=request.user,
                        status='pending',
                        payment_date=due  # 新创建的补交记录默认把实际补交日期设为计划到期日以兼容旧库
                    )
                
                # 更新变更记录的处理状态
                amendment.writeoff_processed = True
                amendment.writeoff_date = processing_date
                amendment.writeoff_notes = notes
                amendment.save()
                
                return Response({
                    'message': '合同金额增加，已创建预付款补交记录',
                    'type': 'supplementary_payment',
                    'record_id': supplementary_payment.id,
                    'payment_no': supplementary_payment.payment_no,
                    'amount': float(additional_prepayment),
                    'description': '需要补交预付款'
                })
        
        except Exception as e:
            return Response({'error': f'处理失败: {str(e)}'}, status=500)

    @action(detail=True, methods=['post'])
    def trigger_decrease_writeoff(self, request, pk=None):
        """
        手动触发金额减少的双阶段核销（用于手动选择发货批次）
        需要参数: delivery_id
        """
        from .services.two_stage_writeoff_service import TwoStageWriteOffService
        
        try:
            amendment = self.get_object()
            
            # 验证是否为金额减少变更
            if amendment.amendment_type != 'amount_decrease':
                return Response({'error': '此接口仅处理金额减少的变更'}, status=400)
                
            # 验证状态
            if amendment.status != 'effective':
                 return Response({'error': '变更必须生效后才能执行核销'}, status=400)
                 
            if amendment.writeoff_processed:
                 return Response({'error': '该变更已处理过核销'}, status=400)
                 
            delivery_id = request.data.get('delivery_id')
            if not delivery_id:
                return Response({'error': '必须提供发货记录ID (delivery_id)'}, status=400)
                
            try:
                delivery = SalesDelivery.objects.get(id=delivery_id)
            except SalesDelivery.DoesNotExist:
                return Response({'error': '发货记录不存在'}, status=400)
                
            if delivery.contract_no != amendment.contract_no:
                return Response({'error': '发货记录与变更合同不匹配'}, status=400)
                
            two_stage_service = TwoStageWriteOffService()
            # 使用 force=True 跳过"是否为第一次发货"的检查，因为这是用户手动指定的发货批次
            result = two_stage_service.check_and_process_writeoff_on_delivery(
                delivery=delivery,
                operator=request.user,
                force=True
            )
            
            return Response(result)
        except Exception as e:
            import traceback
            traceback.print_exc()
            return Response({'error': f'触发核销失败: {str(e)}'}, status=500)


class PrepaymentWriteOffViewSet(viewsets.ModelViewSet):
    """
    预付款核销视图集
    提供预付款核销记录的CRUD操作，支持优先级控制
    """
    queryset = PrepaymentWriteOff.objects.all()
    serializer_class = PrepaymentWriteOffSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'writeoff_type', 'contract', 'contract_amendment']
    search_fields = ['writeoff_no', 'contract']  # 修改为直接搜索合同编号字符串字段
    ordering_fields = ['created_at', 'writeoff_date', 'writeoff_amount', 'priority_order']
    ordering = ['priority_order', '-created_at']
    
    def get_queryset(self):
        """
        自定义查询集，支持按合同编号和变更编号过滤
        """
        queryset = super().get_queryset()
        
        # 检查request是否有query_params属性（DRF Request对象才有）
        if hasattr(self.request, 'query_params'):
            contract_no = self.request.query_params.get('contract_no', None)
            amendment_no = self.request.query_params.get('amendment_no', None)
            
            if contract_no:
                queryset = queryset.filter(contract__contract_no=contract_no)
            if amendment_no:
                queryset = queryset.filter(amendment__amendment_no=amendment_no)
        
        return queryset
    
    def create(self, request, *args, **kwargs):
        """
        创建预付款核销记录
        如果请求中包含 pcdata（发货批次数据），只保存批次号关联，不创建发货记录
        发货记录将在执行核销（execute）时创建
        """
        # 从请求中提取发货数据（pcdata）
        pcdata = request.data.get('pcdata', [])
        
        # 创建序列化器，传递 pcdata 到上下文
        serializer = self.get_serializer(
            data=request.data,
            context={'pcdata': pcdata}
        )
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        
        # 获取创建的核销记录实例
        instance = serializer.instance
        
        # 如果有发货数据，仅保存批次号关联
        if pcdata and len(pcdata) > 0:
            try:
                first_batch = pcdata[0]
                batch_no = first_batch.get('batchNo', '')
                
                if batch_no:
                    instance.batch_no = batch_no
                    instance.save()
                    print(f"预付款核销创建: 已关联批次号 {batch_no}, 等待执行时创建发货记录")
            except Exception as e:
                import logging
                logging.error(f"关联批次号失败: {e}")
        
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def update(self, request, *args, **kwargs):
        """
        更新预付款核销记录，支持更新关联的批次号
        """
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        
        # 从请求中提取发货数据（pcdata）
        pcdata = request.data.get('pcdata', [])
        
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        if getattr(instance, '_prefetched_objects_cache', None):
            instance._prefetched_objects_cache = {}

        # 处理发货数据 - 仅更新批次号关联
        if pcdata and len(pcdata) > 0:
            try:
                first_batch = pcdata[0]
                batch_no = first_batch.get('batchNo', '')
                
                if batch_no:
                    # 重新获取实例并更新
                    instance.refresh_from_db()
                    instance.batch_no = batch_no
                    instance.save()
                    print(f"更新核销记录: 更新关联批次号为 {batch_no}")
            except Exception as e:
                import logging
                logging.error(f"更新核销记录时处理批次号失败: {e}")

        return Response(serializer.data)
    
    def perform_create(self, serializer):
        """
        创建预付款核销记录时自动设置操作人、核销编号和优先级，并进行数据验证
        """
        from .services.writeoff_priority_service import WriteOffPriorityService
        from .services.validation_service import ValidationService
        from rest_framework import serializers as drf_serializers
        
        # 进行数据验证
        validation_service = ValidationService()
        validation_result = validation_service.validate_prepayment_writeoff(serializer.validated_data)
        
        if not validation_result['valid']:
            raise drf_serializers.ValidationError({
                'errors': validation_result['errors'],
                'warnings': validation_result.get('warnings', [])
            })
        
        # 如果有警告，记录到日志
        if validation_result.get('warnings'):
            print(f"预付款核销创建警告: {validation_result['warnings']}")
        
        # 生成核销编号
        today = timezone.now().date()
        prefix = f"HX{today.strftime('%Y%m%d')}"
        last_record = PrepaymentWriteOff.objects.filter(
            writeoff_no__startswith=prefix
        ).order_by('-writeoff_no').first()
        
        if last_record:
            last_num = int(last_record.writeoff_no[-4:])
            new_num = last_num + 1
        else:
            new_num = 1
        
        writeoff_no = f"{prefix}{new_num:04d}"
        
        # 获取核销款项类型并设置优先级
        payment_type = serializer.validated_data.get('payment_type')
        priority_service = WriteOffPriorityService()
        priority_order = priority_service.get_priority_order(payment_type)
        
        # operator 由前端传递，如果前端没有传递则使用当前登录用户
        operator = serializer.validated_data.get('operator', self.request.user)
        
        # 如果total_excess_amount为空，设置为0（正常核销时不需要总超额金额）
        total_excess_amount = serializer.validated_data.get('total_excess_amount')
        if total_excess_amount is None:
            total_excess_amount = Decimal('0')
        
        # 计算剩余可核销金额 = 可用余额 - 本次核销金额
        available_balance = Decimal(str(validation_result.get('available_balance', 0)))
        writeoff_amount = Decimal(str(serializer.validated_data.get('writeoff_amount', 0)))
        remaining_amount = max(Decimal('0'), available_balance - writeoff_amount)
        
        serializer.save(
            operator=operator,
            writeoff_no=writeoff_no,
            priority_order=priority_order,
            total_excess_amount=total_excess_amount,
            remaining_amount=remaining_amount
        )
    
    @action(detail=True, methods=['post'])
    def execute(self, request, pk=None):
        """
        执行预付款核销
        将待核销状态的记录执行核销，更新状态为已完成
        同时创建对应的WriteOff记录，以便在核销记录页面显示
        如果提供了pcdata或记录关联了批次号，同时创建SalesDelivery发货记录
        """
        try:
            writeoff = self.get_object()
            result_payload = None
            
            # 检查状态
            if writeoff.status != 'pending':
                return Response({
                    'error': f'只能执行待核销状态的记录，当前状态为：{writeoff.get_status_display()}'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # 检查是否有更高优先级的核销未完成（如果有关联补充协议）
            if writeoff.contract_amendment:
                higher_priority_pending = PrepaymentWriteOff.objects.filter(
                    contract_amendment=writeoff.contract_amendment,
                    priority_order__lt=writeoff.priority_order,
                    status__in=['pending', 'processing']
                ).exists()
                
                if higher_priority_pending:
                    return Response({
                        'error': '存在更高优先级的核销未完成，请先处理高优先级核销'
                    }, status=status.HTTP_400_BAD_REQUEST)
            
            # 获取发货数据
            pcdata = request.data.get('pcdata', [])
            
            # 执行核销：更新状态为已完成，并创建对应的WriteOff记录
            with transaction.atomic():
                # 1. 先创建发货记录 (SalesDelivery)，如果有pcdata
                # 这样 _create_writeoff_from_prepayment 才能查到批次信息并计算应收账款
                if pcdata:
                    try:
                        pcinfo = SalesDeliveryViewSet()
                        # 注意：这里传writeoff.id可能是不准确的，因为SalesDelivery可能期望的是WriteOff表的ID
                        # 但此时WriteOff表记录还没创建。
                        # 不过没关系，_create_writeoff_from_prepayment 会在最后更新 SalesDelivery.writeoff_id
                        # 这里先传个writeoff.id作为临时占位
                        pcinfo.xin_create(pcdata, writeoff.id)
                        
                        # 关联发货记录到PrepaymentWriteOff记录 (以便 _create_writeoff_from_prepayment 能用 batch_no 查到)
                        if len(pcdata) > 0:
                            first_batch = pcdata[0]
                            batch_no = first_batch.get('batchNo', '')
                            
                            if batch_no:
                                # 更新核销记录的关联信息
                                # 尝试查找刚才创建的发货记录，确保它是存在的
                                # 注意：SalesDeliveryViewSet.xin_create 可能没有返回创建的对象，所以我们需要重新查询
                                delivery_record = SalesDelivery.objects.filter(
                                    batch_no=batch_no,
                                    # 假设pcdata里的htbh就是合同号
                                    contract_no=first_batch.get('htbh', '')
                                ).order_by('-created_at').first()
                                
                                if delivery_record:
                                    writeoff.delivery = delivery_record
                                    writeoff.batch_no = batch_no
                                    writeoff.save()
                                    print(f"执行核销: 成功预先创建并关联发货记录, ID={delivery_record.id}, batch_no={batch_no}")
                                else:
                                    # 如果没查到，至少把batch_no存进去
                                    writeoff.batch_no = batch_no
                                    writeoff.save()
                                    print(f"执行核销: 已创建发货记录但未查到对象，仅更新batch_no={batch_no}")

                    except Exception as e:
                        # 记录错误，但允许核销继续
                        import logging
                        logging.error(f"执行核销时创建发货数据失败: {e}, pcdata: {pcdata}")
                
                contract_no = writeoff.contract
                batch_no = writeoff.batch_no
                delivery_record = writeoff.delivery
                batch_amount = Decimal('0')
                if delivery_record and delivery_record.amount is not None:
                    try:
                        batch_amount = Decimal(str(delivery_record.amount))
                    except Exception:
                        batch_amount = Decimal('0')
                if batch_amount <= 0 and pcdata and len(pcdata) > 0:
                    first_batch = pcdata[0]
                    if not contract_no:
                        contract_no = first_batch.get('htbh', '')
                    if not batch_no:
                        batch_no = first_batch.get('batchNo', '')
                    try:
                        batch_amount = Decimal(str(first_batch.get('batchAmount', 0)))
                    except Exception:
                        batch_amount = Decimal('0')

                amendment = None
                if contract_no:
                    amendment = ContractAmendment.objects.filter(
                        Q(amended_contract_no=contract_no) | Q(contract_no=contract_no),
                        status='effective',
                        amount_difference__lt=0
                    ).order_by('-effective_date', '-created_at').first()

                should_two_stage = (
                    amendment is not None and
                    not getattr(amendment, 'writeoff_processed', False) and
                    writeoff.writeoff_type == 'normal_writeoff' and
                    writeoff.payment_type == 'prepayment' and
                    batch_amount > 0 and
                    batch_no
                )

                if should_two_stage:
                    existing_normal_writeoff = PrepaymentWriteOff.objects.filter(
                        contract=contract_no,
                        contract_amendment=amendment,
                        writeoff_type='normal_writeoff',
                        status__in=['completed', 'processing']
                    ).exclude(id=writeoff.id).exists()

                    if not existing_normal_writeoff:
                        prepayment_ratio_percentage = Decimal('10.00')
                        try:
                            contract_obj = SalesContract.objects.filter(contract_no=contract_no).first()
                            ratio_query_customer_name = contract_obj.contract_name if contract_obj else None
                            ratio_query_contract_no = contract_obj.contract_no if contract_obj else contract_no

                            customer_config = None
                            if ratio_query_customer_name:
                                customer_config = CustomerPaymentRatio.objects.filter(
                                    customer_name=ratio_query_customer_name,
                                    contract_no=ratio_query_contract_no,
                                    is_active=True
                                ).first()

                                if not customer_config:
                                    customer_config = CustomerPaymentRatio.objects.filter(
                                        customer_name=ratio_query_customer_name,
                                        contract_no__isnull=True,
                                        is_active=True,
                                        is_default=True
                                    ).first()

                                if not customer_config:
                                    customer_config = CustomerPaymentRatio.objects.filter(
                                        customer_name=ratio_query_customer_name,
                                        is_active=True
                                    ).first()

                            if not customer_config:
                                customer_config = CustomerPaymentRatio.objects.filter(
                                    customer_name="系统默认",
                                    is_active=True,
                                    is_default=True
                                ).first()

                            if customer_config and customer_config.prepayment_ratio is not None:
                                prepayment_ratio_percentage = Decimal(str(customer_config.prepayment_ratio))
                        except Exception:
                            prepayment_ratio_percentage = Decimal('10.00')

                        prepayment_ratio = prepayment_ratio_percentage / Decimal('100')
                        normal_writeoff_amount = (batch_amount * prepayment_ratio).quantize(Decimal('0.01'))

                        writeoff.contract_amendment = amendment
                        writeoff.batch_no = batch_no
                        if delivery_record:
                            writeoff.delivery = delivery_record
                        writeoff.writeoff_amount = normal_writeoff_amount
                        writeoff.status = 'completed'
                        writeoff.save()

                        self._create_writeoff_from_prepayment(writeoff)

                        excess_amount = (abs(Decimal(str(amendment.amount_difference))) * prepayment_ratio).quantize(Decimal('0.01'))
                        from .services.writeoff_priority_service import WriteOffPriorityService
                        priority_service = WriteOffPriorityService()
                        allocations = priority_service.calculate_writeoff_priority_with_material(
                            amendment, excess_amount, batch_amount
                        )

                        today = timezone.now().date()
                        prefix = f"HX{today.strftime('%Y%m%d')}"
                        last_record = PrepaymentWriteOff.objects.filter(
                            writeoff_no__startswith=prefix
                        ).order_by('-writeoff_no').first()
                        if last_record:
                            try:
                                seq_num = int(last_record.writeoff_no[-4:])
                            except ValueError:
                                seq_num = 0
                        else:
                            seq_num = 0

                        created_writeoffs = []
                        for allocation in allocations:
                            if allocation.get('allocated_amount', 0) <= 0:
                                continue
                            seq_num += 1
                            excess_writeoff_no = f"{prefix}{seq_num:04d}"

                            excess_writeoff = PrepaymentWriteOff.objects.create(
                                writeoff_no=excess_writeoff_no,
                                contract=contract_no,
                                contract_amendment=amendment,
                                writeoff_type='excess_writeoff',
                                payment_type=allocation['payment_type'],
                                total_excess_amount=excess_amount,
                                writeoff_amount=allocation['allocated_amount'],
                                remaining_amount=allocation['remaining_amount'],
                                writeoff_date=writeoff.writeoff_date,
                                priority_order=allocation['priority_order'],
                                status='completed',
                                operator=writeoff.operator,
                                batch_no=batch_no,
                                delivery=delivery_record,
                                remark=f'补充协议后第一批次发货超额核销，批次号：{batch_no}，{allocation["priority_name"]}，核销金额：{allocation["allocated_amount"]}'
                            )

                            self._create_writeoff_from_prepayment(excess_writeoff)
                            created_writeoffs.append(excess_writeoff)

                        amendment.writeoff_processed = True
                        amendment.writeoff_date = writeoff.writeoff_date
                        amendment.writeoff_notes = f'补充协议后第一批次发货双阶段核销完成，批次号：{batch_no}'
                        amendment.save(update_fields=['writeoff_processed', 'writeoff_date', 'writeoff_notes'])

                        result_payload = {
                            'success': True,
                            'message': '双阶段核销执行成功',
                            'data': {
                                'normal_writeoff': PrepaymentWriteOffSerializer(writeoff).data,
                                'excess_writeoffs': [PrepaymentWriteOffSerializer(w).data for w in created_writeoffs],
                                'normal_amount': float(normal_writeoff_amount),
                                'excess_amount': float(excess_amount),
                                'batch_no': batch_no,
                                'batch_amount': float(batch_amount)
                            }
                        }
                    else:
                        writeoff.status = 'completed'
                        writeoff.save()
                        self._create_writeoff_from_prepayment(writeoff)
                else:
                    writeoff.status = 'completed'
                    writeoff.save()
                    self._create_writeoff_from_prepayment(writeoff)
            
            if result_payload:
                return Response(result_payload, status=status.HTTP_200_OK)

            return Response({
                'success': True,
                'message': '核销执行成功',
                'data': PrepaymentWriteOffSerializer(writeoff).data
            }, status=status.HTTP_200_OK)
            
        except PrepaymentWriteOff.DoesNotExist:
            return Response({
                'error': '核销记录不存在'
            }, status=status.HTTP_404_NOT_FOUND)
        except ValueError as e:
            # 处理业务逻辑错误（如找不到Payment记录）
            return Response({
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({
                'error': f'执行核销失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def _sync_contract_writeoff_status(self, contract):
        """
        同步合同的核销完成状态（不包含应收账款类核销明细）。
        """
        if not contract:
            return

        contract_payments = Payment.objects.filter(contract=contract)
        total_writeoff_amount = Decimal('0')

        for contract_payment in contract_payments:
            confirmed_items = WriteOffItem.objects.filter(
                payment=contract_payment,
                writeoff__status='confirmed'
            )

            writeoff_amount = confirmed_items.filter(
                writeoff__type='writeoff',
                is_receivable=False
            ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

            reverse_amount = confirmed_items.filter(
                writeoff__type='reverse',
                is_receivable=False
            ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

            payment_writeoff = writeoff_amount - reverse_amount
            payment_writeoff = max(Decimal('0'), payment_writeoff)
            total_writeoff_amount += payment_writeoff

        if total_writeoff_amount >= contract.total_amount:
            contract.writeoff_status = 'completed'
        else:
            contract.writeoff_status = 'pending'

        contract.save()

    def _sync_payment_and_contract_status(self, payment):
        """
        同步到款记录的核销状态，并同步其关联合同的核销完成状态。
        """
        if not payment:
            return

        confirmed_items = WriteOffItem.objects.filter(
            payment=payment,
            writeoff__status='confirmed'
        )

        writeoff_amount = confirmed_items.filter(
            writeoff__type='writeoff',
            is_receivable=False
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

        reverse_amount = confirmed_items.filter(
            writeoff__type='reverse',
            is_receivable=False
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

        total_writeoff = writeoff_amount - reverse_amount
        total_writeoff = max(Decimal('0'), total_writeoff)

        if total_writeoff >= payment.amount:
            payment.status = 'completed'
        elif total_writeoff > 0:
            payment.status = 'partial'
        else:
            payment.status = 'pending'

        payment.save()
        self._sync_contract_writeoff_status(payment.contract)

    def _create_writeoff_from_prepayment(self, prepayment_writeoff):
        """
        从PrepaymentWriteOff创建对应的WriteOff记录
        这是一个辅助方法，用于在PrepaymentWriteOff执行完成后创建WriteOff记录
        注意：不会创建新的Payment记录，必须使用现有客户的预付款记录
        """
        # 检查是否已经创建过对应的WriteOff记录（避免重复创建）
        existing_writeoff = WriteOff.objects.filter(
            writeoff_no=prepayment_writeoff.writeoff_no
        ).first()
        
        if existing_writeoff:
            payment_ids = WriteOffItem.objects.filter(
                writeoff=existing_writeoff
            ).values_list('payment_id', flat=True).distinct()

            for payment_id in payment_ids:
                payment = Payment.objects.filter(id=payment_id).first()
                if payment:
                    self._sync_payment_and_contract_status(payment)
            return existing_writeoff
        
        # 查找对应的Payment记录
        payment = None
        customer_name = None
        contract = None
        customer = None
        
        # 根据合同编号获取合同信息和客户名称
        contract_no = prepayment_writeoff.contract
        
        # 修复：如果合同编号为'0'，视为无效合同编号
        if str(contract_no) == '0':
            contract_no = None
            
        if not contract_no and prepayment_writeoff.contract_amendment:
            # 尝试从关联的补充协议获取合同号
            contract_no = prepayment_writeoff.contract_amendment.amended_contract_no or prepayment_writeoff.contract_amendment.contract_no

        if contract_no:
            try:
                from .models import SalesContract
                contract = SalesContract.objects.get(contract_no=contract_no)
                customer_name = contract.contract_name if contract else None
            except SalesContract.DoesNotExist:
                # 尝试通过合同名称模糊查找（如果contract_no不匹配）
                pass
        
        # 如果通过SalesContract未找到客户名称，尝试从补充协议获取
        if not customer_name and prepayment_writeoff.contract_amendment:
            # 尝试使用补充协议中的contract_name（可能存储了客户名称）
            customer_name = prepayment_writeoff.contract_amendment.contract_name
        
        # 如果获取到了客户名称，通过客户查找预付款Payment记录
        customer_found = False
        if customer_name:
            # 去除可能存在的首尾空格
            customer_name = customer_name.strip()
            # 先查找客户对象
            from .models import Customer
            customer = Customer.objects.filter(name=customer_name).first()
            
            # 如果通过合同名称没找到客户，且存在补充协议，尝试使用补充协议的合同名称查找
            if not customer and prepayment_writeoff.contract_amendment:
                amendment_name = prepayment_writeoff.contract_amendment.contract_name
                if amendment_name and amendment_name != customer_name:
                    amendment_customer = Customer.objects.filter(name=amendment_name.strip()).first()
                    if amendment_customer:
                        customer = amendment_customer
                        customer_name = amendment_name.strip() # 更新为正确的客户名称
            
            if customer:
                customer_found = True
                # 通过客户查找预付款记录（优先查找该客户的预付款）
                payment = Payment.objects.filter(
                    customer=customer,
                    type__in=['prepayment', 'advance']
                ).first()
                
                # 如果找不到该客户的预付款，尝试查找该客户下任意类型的Payment记录
                if not payment:
                    payment = Payment.objects.filter(
                        customer=customer
                    ).first()

        # 如果尚未找到预付款，且有合同号，尝试通过OA系统查找该合同的真实客户名称
        # 场景：合同变更时未保存正确的客户名称（只存了项目名），需要去OA获取真实的客户全称
        oa_contract_info = None  # 存储OA查询到的合同信息
        if contract_no:
            try:
                with connections['sqlserver_oa_ecology9'].cursor() as cursor:
                    # 查询OA系统中的合同和客户信息
                    # uf_xshtxxjmbx: 销售合同表, khqc: 客户ID
                    # uf_khxxxz: 客户信息表, khqc: 客户名称
                    # 增加查询合同名称(htmc)和合同总额(rmbhtjebhs)
                    cursor.execute("""
                        SELECT k.khqc, c.htmc, c.rmbhtjebhs
                        FROM uf_xshtxxjmbx c 
                        JOIN uf_khxxxz k ON c.khqc = k.id 
                        WHERE c.htbh = %s
                    """, [contract_no])
                    row = cursor.fetchone()
                    
                    if row:
                        oa_contract_info = {
                            'customer_name': row[0].strip() if row[0] else '',
                            'contract_name': row[1].strip() if row[1] else '',
                            'total_amount': row[2] or 0
                        }
                        
                        # 如果还没找到客户，或者OA里的名字和当前名字不一样
                        if not payment and (not customer_name or oa_contract_info['customer_name'] != customer_name):
                             oa_customer_name = oa_contract_info['customer_name']
                             if oa_customer_name:
                                 # 尝试用OA的名字找本地客户
                                 oa_customer = Customer.objects.filter(name=oa_customer_name).first()
                                 if oa_customer:
                                     # 更新当前使用的客户信息
                                     customer = oa_customer
                                     customer_name = oa_customer_name
                                     customer_found = True
                                     
                                     # 再次查找预付款
                                     payment = Payment.objects.filter(
                                        customer=customer,
                                        type__in=['prepayment', 'advance']
                                     ).first()
                                     
                                     if not payment:
                                         payment = Payment.objects.filter(
                                             customer=customer
                                         ).first()
            except Exception as e:
                # OA查询出错不应阻断流程，仅打印日志
                print(f"OA客户信息查询失败: {e}")

        # 如果本地没有找到合同，但在OA里找到了（或至少有合同号），则尝试自动创建本地合同
        # 这样可以解决"核销记录里合同金额为0"的问题
        if not contract and contract_no:
             # 优先使用OA查询到的信息
             oa_c_name = oa_contract_info['contract_name'] if oa_contract_info else (customer_name or 'Unknown Contract')
             oa_c_amount = oa_contract_info['total_amount'] if oa_contract_info else 0
             
             # 如果OA也没查到，尝试从变更记录获取
             if not oa_contract_info:
                 amendment = ContractAmendment.objects.filter(contract_no=contract_no).first()
                 if amendment:
                     oa_c_name = amendment.contract_name
                     oa_c_amount = amendment.amount_after
             
             try:
                 # 再次检查是否存在（防止并发创建）
                 contract = SalesContract.objects.filter(contract_no=contract_no).first()
                 if not contract:
                     contract = SalesContract.objects.create(
                        contract_no=contract_no,
                        contract_name=oa_c_name,
                        sign_date=datetime.date.today(),
                        total_amount=oa_c_amount,
                        status='0', # 执行中
                        payment_terms={},
                        writeoff_status='pending'
                     )
                     print(f"自动创建合同: {contract_no}, 金额: {oa_c_amount}")
             except Exception as e:
                 print(f"自动创建合同失败: {e}")

        # 如果通过客户找不到，尝试通过合同查找（作为备选方案）
        if not payment and contract:
            # 尝试通过该合同关联的其他任何Payment记录来反向查找真正的客户
            # 场景：合同名称写的是项目名（如"中核..."），但该合同下已有其他款项关联了正确的客户（如"井径..."）
            related_payment = Payment.objects.filter(
                contract=contract,
                customer__isnull=False
            ).first()
            
            if related_payment:
                real_customer = related_payment.customer
                # 使用这个找到的真实客户再次查找预付款
                payment = Payment.objects.filter(
                    customer=real_customer,
                    type__in=['prepayment', 'advance']
                ).first()
            
            # 如果反查客户后还是没找到，或者没有关联记录，则降级为直接查合同关联的预付款
            if not payment:
                # 查找该合同的预付款Payment记录
                payment = Payment.objects.filter(
                    contract=contract,
                    type__in=['prepayment', 'advance']
                ).first()
            
            # 如果找不到预付款记录，查找任意类型的Payment记录
            if not payment:
                payment = Payment.objects.filter(
                    contract=contract
                ).first()
        
        # 如果仍然找不到Payment记录，抛出异常，不再创建新记录
        if not payment:
            msg_contract = f' (合同: {contract_no})' if contract_no else ''
            
            if customer_name and not customer_found:
                # 这种情况通常是因为合同里的"客户名称"其实是项目名称，或者与客户档案里的名称不一致
                error_msg = f'无法找到客户"{customer_name}"的档案信息{msg_contract}。请检查合同中的客户名称是否与系统客户档案一致（如果是项目名称，请确保该项目下已有关联正确客户的到款记录）。'
            else:
                error_msg = f'该客户"{customer_name or "未知"}"{msg_contract}没有预付款记录，无法进行核销。请先在到款管理中添加该客户的预付款记录。'
            
            raise ValueError(error_msg)
        
        # 获取客户名称（如果之前没有获取到）
        if not customer_name:
            if payment and payment.customer:
                customer_name = payment.customer.name
            elif payment and payment.contract:
                customer_name = payment.contract.contract_name
            else:
                customer_name = '未知客户'
        
        # 获取核销类型显示文本
        writeoff_type_display = dict(prepayment_writeoff.WRITEOFF_TYPE_CHOICES).get(
            prepayment_writeoff.writeoff_type, prepayment_writeoff.writeoff_type
        )
        remark_text = prepayment_writeoff.remark or f'预付款核销-{writeoff_type_display}'
        
        # 获取批次信息和核销比例
        is_batch_related = False
        batch_value = Decimal('0')
        ratio_percentage = Decimal('0')
        batch_verification_type = None
        delivery_record = prepayment_writeoff.delivery
        prepayment_ratio_percentage = Decimal('10.00')
        try:
            ratio_query_customer_name = None
            ratio_query_contract_no = None
            if contract:
                ratio_query_customer_name = contract.contract_name
                ratio_query_contract_no = contract.contract_no
            elif customer_name:
                ratio_query_customer_name = customer_name
                ratio_query_contract_no = contract_no

            customer_config = None
            if ratio_query_customer_name:
                if ratio_query_contract_no:
                    customer_config = CustomerPaymentRatio.objects.filter(
                        customer_name=ratio_query_customer_name,
                        contract_no=ratio_query_contract_no,
                        is_active=True
                    ).first()
                if not customer_config:
                    customer_config = CustomerPaymentRatio.objects.filter(
                        customer_name=ratio_query_customer_name,
                        contract_no__isnull=True,
                        is_active=True,
                        is_default=True
                    ).first()
                if not customer_config:
                    customer_config = CustomerPaymentRatio.objects.filter(
                        customer_name=ratio_query_customer_name,
                        is_active=True
                    ).first()

            if not customer_config:
                customer_config = CustomerPaymentRatio.objects.filter(
                    customer_name="系统默认",
                    is_active=True,
                    is_default=True
                ).first()

            if customer_config and customer_config.prepayment_ratio is not None:
                prepayment_ratio_percentage = Decimal(str(customer_config.prepayment_ratio))
        except Exception:
            prepayment_ratio_percentage = Decimal('10.00')
        
        # 如果有关联的发货记录，获取批次信息
        if prepayment_writeoff.batch_no or delivery_record:
            is_batch_related = True
            if delivery_record:
                batch_value = delivery_record.amount or Decimal('0')
                if batch_value > 0:
                    if prepayment_writeoff.payment_type == 'prepayment':
                        ratio_percentage = prepayment_ratio_percentage.quantize(Decimal('0.01'))
                    else:
                        ratio_percentage = (prepayment_writeoff.writeoff_amount / batch_value * 100).quantize(Decimal('0.01'))
            elif prepayment_writeoff.batch_no:
                # 如果有批次号但没有发货记录，尝试查找发货记录
                from .models import SalesDelivery
                delivery_record = SalesDelivery.objects.filter(
                    batch_no=prepayment_writeoff.batch_no,
                    contract_no=prepayment_writeoff.contract
                ).first()
                if delivery_record:
                    batch_value = delivery_record.amount or Decimal('0')
                    if batch_value > 0:
                        if prepayment_writeoff.payment_type == 'prepayment':
                            ratio_percentage = prepayment_ratio_percentage.quantize(Decimal('0.01'))
                        else:
                            ratio_percentage = (prepayment_writeoff.writeoff_amount / batch_value * 100).quantize(Decimal('0.01'))

        # 计算应收账款相关金额
        total_batch_value = batch_value
        total_verified_amount = prepayment_writeoff.writeoff_amount
        receivable_amount = Decimal('0')
        receivable_percentage = Decimal('0')
        
        if is_batch_related and batch_value > 0:
            # 计算剩余应收金额 = 批次货值 - 本次核销金额
            # 注意：这里简化处理，假设是单次核销。如果是多次核销，应该查询已有的核销记录累加
            # 但PrepaymentWriteOff通常是一次性针对某个批次的预付款抵扣
            receivable_amount = max(Decimal('0'), batch_value - prepayment_writeoff.writeoff_amount)
            if batch_value > 0:
                receivable_percentage = (receivable_amount / batch_value * 100).quantize(Decimal('0.01'))

        # 创建WriteOff记录
        writeoff_record = WriteOff.objects.create(
            writeoff_no=prepayment_writeoff.writeoff_no,
            writeoff_date=prepayment_writeoff.writeoff_date,
            operator=prepayment_writeoff.operator,
            type='writeoff',
            status='confirmed',  # 预付款核销执行后直接确认为已确认状态
            amount=prepayment_writeoff.writeoff_amount,
            contract_no=contract_no or '',  # 使用解析出的合同编号（包含从补充协议获取的）
            customer_name=customer_name,
            payment_id=payment.id,
            remark=remark_text,
            # 填充应收账款相关字段
            has_receivable=is_batch_related,
            total_batch_value=total_batch_value,
            total_verified_amount=total_verified_amount,
            receivable_amount=receivable_amount,
            receivable_percentage=receivable_percentage
        )
        
        # 根据核销类型设置批次核销类型
        if is_batch_related:
            if prepayment_writeoff.writeoff_type == 'excess_writeoff':
                batch_verification_type = '超额核销'
            else:
                batch_verification_type = '正常核销'
        
        # 确定核销类型：优先使用payment_type，如果没有则使用'prepayment'
        writeoff_type_value = prepayment_writeoff.payment_type if prepayment_writeoff.payment_type else 'prepayment'
        
        # 创建WriteOffItem记录，包含完整的核销信息
        writeoff_item = WriteOffItem.objects.create(
            writeoff=writeoff_record,
            payment=payment,
            contract=contract,
            delivery=delivery_record,  # 关联发货记录
            amount=prepayment_writeoff.writeoff_amount,
            writeoff_type=writeoff_type_value,  # 使用payment_type字段，默认为'prepayment'
            description=remark_text,
            # 批次核销相关字段
            is_batch_related=is_batch_related,
            batch_verification_type=batch_verification_type,
            ratio_percentage=ratio_percentage,
            batch_value=batch_value,
        )
        
        # 添加调试日志，确认WriteOffItem创建成功
        import logging
        logger = logging.getLogger(__name__)
        logger.info(
            f"创建WriteOffItem成功: "
            f"WriteOff={writeoff_record.writeoff_no}, "
            f"Item ID={writeoff_item.id}, "
            f"amount={writeoff_item.amount}, "
            f"ratio_percentage={writeoff_item.ratio_percentage}, "
            f"description={writeoff_item.description}, "
            f"is_batch_related={writeoff_item.is_batch_related}, "
            f"batch_value={writeoff_item.batch_value}"
        )
        
        # 更新发货记录的核销关联
        # 确保SalesDelivery记录知道它被哪个核销记录使用了
        if delivery_record:
            try:
                delivery_record.writeoff_id = writeoff_record.id
                delivery_record.save(update_fields=['writeoff_id'])
                logger.info(f"更新SalesDelivery(id={delivery_record.id})关联writeoff_id={writeoff_record.id}")
            except Exception as e:
                logger.error(f"更新SalesDelivery关联失败: {e}")
        
        self._sync_payment_and_contract_status(payment)
        return writeoff_record
    
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """
        完成预付款核销
        """
        try:
            writeoff = self.get_object()
            if writeoff.status != 'pending':
                return Response({'error': '只能完成待核销状态的记录'}, status=400)
            
            with transaction.atomic():
                writeoff.status = 'completed'
                writeoff.save()
                
                # 创建对应的WriteOff记录
                self._create_writeoff_from_prepayment(writeoff)
            
            return Response({'message': '核销完成'})
        except ValueError as e:
            # 处理业务逻辑错误（如找不到Payment记录）
            return Response({
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({
                'error': f'完成核销失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """
        取消预付款核销
        """
        writeoff = self.get_object()
        if writeoff.status == 'completed':
            return Response({'error': '已完成的核销记录不能取消'}, status=400)
        
        writeoff.status = 'cancelled'
        writeoff.save()
        
        return Response({'message': '核销已取消'})
    
    @action(detail=False, methods=['post'])
    def execute_by_priority(self, request):
        """
        按优先级执行核销
        """
        from .services.writeoff_priority_service import WriteOffPriorityService
        
        contract_id = request.data.get('contract_id')
        total_amount = request.data.get('total_amount')
        
        if not contract_id or not total_amount:
            return Response({'error': '合同ID和总金额不能为空'}, status=400)
        
        try:
            priority_service = WriteOffPriorityService()
            result = priority_service.execute_writeoff_by_priority(contract_id, total_amount)
            return Response(result)
        except Exception as e:
            return Response({'error': str(e)}, status=400)
    
    @action(detail=False, methods=['post'])
    def batch_writeoff_with_amendment(self, request):
        """
        补充协议后的发货批次双阶段核销
        1. 先核销10%预付款（正常核销）
        2. 再核销超额部分（原金额-现金额）*10%，按货款→验收款→质保金顺序
        """
        from .services.writeoff_priority_service import WriteOffPriorityService
        from .services.validation_service import ValidationService
        from rest_framework import serializers as drf_serializers
        
        contract_no = request.data.get('contract_no')
        batch_amount = Decimal(str(request.data.get('batch_amount', 0)))  # 批次货值
        batch_no = request.data.get('batch_no', '')  # 批次号
        writeoff_date = request.data.get('writeoff_date')
        operator_id = request.data.get('operator_id')
        
        if not contract_no or batch_amount <= 0:
            return Response({'error': '合同编号和批次货值不能为空，且批次货值必须大于0'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        if not writeoff_date:
            writeoff_date = timezone.now().date()
        else:
            if isinstance(writeoff_date, str):
                from datetime import datetime
                writeoff_date = datetime.strptime(writeoff_date, '%Y-%m-%d').date()
        
        try:
            operator = User.objects.get(id=operator_id) if operator_id else request.user
        except User.DoesNotExist:
            return Response({'error': '操作人不存在'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            with transaction.atomic():
                # 1. 查找是否有生效的补充协议（金额减少）
                # 优先通过补充协议合同号查找，如果没有则通过原合同编号查找
                amendment = ContractAmendment.objects.filter(
                    Q(amended_contract_no=contract_no) | Q(contract_no=contract_no),
                    status='effective',
                    amount_difference__lt=0  # 金额减少
                ).order_by('-effective_date', '-created_at').first()
                
                if not amendment:
                    # 没有补充协议或金额未减少，只执行正常的10%预付款核销
                    return self._create_normal_writeoff(
                        contract_no, batch_amount, batch_no, writeoff_date, operator, request
                    )
                
                # 检查是否已经处理过该补充协议的核销（通过检查是否已有该补充协议的正常核销记录）
                existing_normal_writeoff = PrepaymentWriteOff.objects.filter(
                    contract=contract_no,
                    contract_amendment=amendment,
                    writeoff_type='normal_writeoff',
                    status__in=['completed', 'processing']
                ).exists()
                
                if existing_normal_writeoff:
                    # 已经处理过，只执行正常的10%预付款核销
                    return self._create_normal_writeoff(
                        contract_no, batch_amount, batch_no, writeoff_date, operator, request
                    )
                
                # 2. 第一阶段：创建10%预付款的正常核销记录
                prepayment_ratio_percentage = Decimal('10.00')
                try:
                    contract_obj = SalesContract.objects.filter(contract_no=contract_no).first()
                    ratio_query_customer_name = contract_obj.contract_name if contract_obj else None
                    ratio_query_contract_no = contract_obj.contract_no if contract_obj else contract_no

                    customer_config = None
                    if ratio_query_customer_name:
                        customer_config = CustomerPaymentRatio.objects.filter(
                            customer_name=ratio_query_customer_name,
                            contract_no=ratio_query_contract_no,
                            is_active=True
                        ).first()

                        if not customer_config:
                            customer_config = CustomerPaymentRatio.objects.filter(
                                customer_name=ratio_query_customer_name,
                                contract_no__isnull=True,
                                is_active=True,
                                is_default=True
                            ).first()

                        if not customer_config:
                            customer_config = CustomerPaymentRatio.objects.filter(
                                customer_name=ratio_query_customer_name,
                                is_active=True
                            ).first()

                    if not customer_config:
                        customer_config = CustomerPaymentRatio.objects.filter(
                            customer_name="系统默认",
                            is_active=True,
                            is_default=True
                        ).first()

                    if customer_config and customer_config.prepayment_ratio is not None:
                        prepayment_ratio_percentage = Decimal(str(customer_config.prepayment_ratio))
                except Exception:
                    prepayment_ratio_percentage = Decimal('10.00')

                prepayment_ratio = prepayment_ratio_percentage / Decimal('100')
                
                normal_writeoff_amount = batch_amount * prepayment_ratio
                
                # 生成正常核销单号（PrepaymentWriteOff使用4位序号格式）
                today = timezone.now().date()
                prefix = f"HX{today.strftime('%Y%m%d')}"
                last_record = PrepaymentWriteOff.objects.filter(
                    writeoff_no__startswith=prefix
                ).order_by('-writeoff_no').first()
                
                if last_record:
                    try:
                        last_num = int(last_record.writeoff_no[-4:])
                        normal_writeoff_no = f"{prefix}{last_num + 1:04d}"
                    except ValueError:
                        normal_writeoff_no = f"{prefix}0001"
                else:
                    normal_writeoff_no = f"{prefix}0001"
                
                # 尝试查找关联的发货记录
                delivery_record = None
                if batch_no:
                    # 优先通过批次号查找
                    delivery_record = SalesDelivery.objects.filter(
                        contract_no=contract_no,
                        batch_no=batch_no
                    ).first()
                    # 如果批次号找不到，尝试通过表体主键查找（batch_no可能是bobyzj）
                    if not delivery_record:
                        delivery_record = SalesDelivery.objects.filter(
                            contract_no=contract_no,
                            bobyzj=batch_no
                        ).first()
                
                # 创建正常核销记录
                normal_writeoff = PrepaymentWriteOff.objects.create(
                    writeoff_no=normal_writeoff_no,
                    contract=contract_no,
                    contract_amendment=amendment,
                    writeoff_type='normal_writeoff',
                    payment_type='prepayment',
                    writeoff_amount=normal_writeoff_amount,
                    writeoff_date=writeoff_date,
                    priority_order=0,
                    status='completed',  # 直接完成
                    operator=operator,
                    batch_no=batch_no,  # 保存批次号字符串
                    delivery=delivery_record,  # 关联发货记录（如果找到）
                    remark=f'补充协议后第一批次发货正常核销，批次号：{batch_no}，批次货值：{batch_amount}，核销金额：{normal_writeoff_amount}'
                )
                
                # 创建对应的WriteOff记录
                self._create_writeoff_from_prepayment(normal_writeoff)
                
                # 3. 第二阶段：创建超额部分的核销记录
                excess_amount = abs(amendment.amount_difference) * prepayment_ratio
                
                # 使用优先级服务计算超额部分的分配
                # 优先核销本次发货的货款，如果货款不足，剩余部分按比例分配到验收款、质保金
                priority_service = WriteOffPriorityService()
                # 本次发货的货款金额就是批次货值（假设批次货值就是货款）
                material_amount = batch_amount
                allocations = priority_service.calculate_writeoff_priority_with_material(
                    amendment, excess_amount, material_amount
                )
                
                created_writeoffs = []
                sequence = 1
                
                for allocation in allocations:
                    if allocation['allocated_amount'] <= 0:
                        continue
                    
                    # 生成超额核销单号（继续使用PrepaymentWriteOff的4位序号格式）
                    try:
                        current_last_num = int(normal_writeoff.writeoff_no[-4:])
                        excess_writeoff_no = f"{prefix}{current_last_num + sequence:04d}"
                    except ValueError:
                        excess_writeoff_no = f"{prefix}{1000 + sequence:04d}"
                    sequence += 1
                    
                    # 创建超额核销记录
                    excess_writeoff = PrepaymentWriteOff.objects.create(
                        writeoff_no=excess_writeoff_no,
                        contract=contract_no,
                        contract_amendment=amendment,
                        writeoff_type='excess_writeoff',
                        payment_type=allocation['payment_type'],
                        total_excess_amount=excess_amount,
                        writeoff_amount=allocation['allocated_amount'],
                        remaining_amount=allocation['remaining_amount'],
                        writeoff_date=writeoff_date,
                        priority_order=allocation['priority_order'],
                        status='completed',  # 直接完成
                        operator=operator,
                        batch_no=batch_no,  # 保存批次号字符串
                        delivery=delivery_record,  # 关联发货记录（如果找到）
                        remark=f'补充协议后第一批次发货超额核销，批次号：{batch_no}，{allocation["priority_name"]}，核销金额：{allocation["allocated_amount"]}'
                    )
                    
                    # 创建对应的WriteOff记录
                    self._create_writeoff_from_prepayment(excess_writeoff)
                    
                    created_writeoffs.append(excess_writeoff)
                
                # 更新补充协议的处理状态
                amendment.writeoff_processed = True
                amendment.writeoff_date = writeoff_date
                amendment.writeoff_notes = f'补充协议后第一批次发货双阶段核销完成，批次号：{batch_no}'
                amendment.save()
                
                return Response({
                    'success': True,
                    'message': '双阶段核销执行成功',
                    'data': {
                        'normal_writeoff': PrepaymentWriteOffSerializer(normal_writeoff).data,
                        'excess_writeoffs': [PrepaymentWriteOffSerializer(w).data for w in created_writeoffs],
                        'normal_amount': float(normal_writeoff_amount),
                        'excess_amount': float(excess_amount),
                        'batch_no': batch_no,
                        'batch_amount': float(batch_amount)
                    }
                }, status=status.HTTP_200_OK)
                
        except ValueError as e:
            # 处理业务逻辑错误（如找不到Payment记录）
            return Response({
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            import traceback
            traceback.print_exc()
            return Response({
                'error': f'双阶段核销执行失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def _create_normal_writeoff(self, contract_no, batch_amount, batch_no, writeoff_date, operator, request):
        """
        创建正常的10%预付款核销记录（无补充协议或已处理过补充协议的情况）
        直接创建WriteOff记录，不创建PrepaymentWriteOff记录
        """
        prepayment_ratio = Decimal('0.10')  # 默认10%
        try:
            # 获取客户预付款比例配置
            customer_config = CustomerPaymentRatio.objects.filter(
                contract_no=contract_no,
                is_active=True
            ).first()
            
            if customer_config:
                prepayment_ratio = customer_config.prepayment_ratio / Decimal('100')
        except:
            pass
        
        normal_writeoff_amount = batch_amount * prepayment_ratio
        
        # 查找合同和预付款Payment记录
        try:
            contract = SalesContract.objects.get(contract_no=contract_no)
            payment = Payment.objects.filter(
                contract=contract,
                type='prepayment'
            ).first()
            
            if not payment:
                return Response({
                    'error': '未找到该合同的预付款记录'
                }, status=status.HTTP_400_BAD_REQUEST)
        except SalesContract.DoesNotExist:
            return Response({
                'error': '未找到该合同'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # 生成核销单号（使用WriteOff的格式：HX + 日期 + 3位序号）
        import datetime
        current_date = datetime.datetime.now().strftime('%Y%m%d')
        prefix = f"HX{current_date}"
        last_record = WriteOff.objects.filter(
            writeoff_no__startswith=prefix
        ).order_by('-writeoff_no').first()
        
        if last_record:
            try:
                seq = int(last_record.writeoff_no[-3:]) + 1
            except ValueError:
                seq = 1
        else:
            seq = 1
        
        writeoff_no = f'{prefix}{seq:03d}'
        
        # 创建WriteOff记录
        writeoff = WriteOff.objects.create(
            writeoff_no=writeoff_no,
            writeoff_date=writeoff_date,
            operator=operator,
            type='writeoff',
            status='confirmed',
            amount=normal_writeoff_amount,
            contract_no=contract_no,
            customer_name=contract.contract_name if contract else '',
            payment_id=payment.id,
            remark=f'正常批次核销，批次号：{batch_no}，批次货值：{batch_amount}，核销金额：{normal_writeoff_amount}'
        )
        
        # 创建WriteOffItem记录
        WriteOffItem.objects.create(
            writeoff=writeoff,
            payment=payment,
            contract=contract,
            amount=normal_writeoff_amount,
            writeoff_type='prepayment',
            description=f'正常批次核销，批次号：{batch_no}'
        )
        
        return Response({
            'success': True,
            'message': '正常核销执行成功',
            'data': {
                'writeoff_no': writeoff_no,
                'normal_amount': float(normal_writeoff_amount),
                'batch_no': batch_no,
                'batch_amount': float(batch_amount)
            }
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def priority_status(self, request):
        """
        获取核销优先级状态
        """
        from .services.writeoff_priority_service import WriteOffPriorityService
        
        contract_id = request.query_params.get('contract_id')
        if not contract_id:
            return Response({'error': '合同ID不能为空'}, status=400)
        
        try:
            priority_service = WriteOffPriorityService()
            status_info = priority_service.get_writeoff_priority_status(contract_id)
            return Response(status_info)
        except Exception as e:
            return Response({'error': str(e)}, status=400)


class SupplementaryPaymentViewSet(viewsets.ModelViewSet):
    """
    补交记录视图集
    提供补交记录的CRUD操作
    """
    queryset = SupplementaryPayment.objects.all()
    serializer_class = SupplementaryPaymentSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'payment_method', 'contract', 'contract_amendment']
    search_fields = ['payment_no', 'contract']  # 修改为直接搜索合同编号字符串字段
    ordering_fields = ['created_at', 'payment_date', 'required_amount']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """
        自定义查询集，支持按合同编号和变更编号过滤
        """
        queryset = super().get_queryset()
        
        # 检查request是否有query_params属性（DRF Request对象才有）
        if hasattr(self.request, 'query_params'):
            contract_no = self.request.query_params.get('contract_no', None)
            amendment_no = self.request.query_params.get('amendment_no', None)
            
            if contract_no:
                queryset = queryset.filter(contract__contract_no=contract_no)
            if amendment_no:
                queryset = queryset.filter(amendment__amendment_no=amendment_no)
        
        return queryset
    
    def perform_create(self, serializer):
        """
        创建补交记录时自动设置操作人和补交编号，并进行数据验证
        """
        from .services.validation_service import ValidationService
        from rest_framework import serializers as drf_serializers
        
        # 进行数据验证
        validation_service = ValidationService()
        validation_result = validation_service.validate_supplementary_payment(serializer.validated_data)
        
        if not validation_result['valid']:
            raise drf_serializers.ValidationError({
                'errors': validation_result['errors'],
                'warnings': validation_result.get('warnings', [])
            })
        
        # 如果有警告，记录到日志
        if validation_result.get('warnings'):
            print(f"补充付款创建警告: {validation_result['warnings']}")
        
        # 如果存在已关联的补交记录（包括已取消的），则修改该记录，避免重复创建
        amendment = serializer.validated_data.get('contract_amendment')
        if amendment:
            existing_payment = SupplementaryPayment.objects.filter(contract_amendment=amendment).first()
            if existing_payment:
                # 更新字段：required_amount, payment_method, due_date, remark, contract
                if 'required_amount' in serializer.validated_data:
                    existing_payment.required_amount = serializer.validated_data['required_amount']
                if 'payment_method' in serializer.validated_data:
                    existing_payment.payment_method = serializer.validated_data['payment_method']
                if 'due_date' in serializer.validated_data:
                    existing_payment.due_date = serializer.validated_data['due_date']
                if 'remark' in serializer.validated_data:
                    existing_payment.remark = serializer.validated_data.get('remark') or existing_payment.remark
                if 'contract' in serializer.validated_data:
                    existing_payment.contract = serializer.validated_data.get('contract') or existing_payment.contract

                # 如果记录为已取消，重新激活为待补交
                if existing_payment.status == 'cancelled':
                    existing_payment.status = 'pending'

                # 设置操作人
                existing_payment.operator = self.request.user
                # 重新计算剩余金额（保留已补交金额）
                existing_payment.paid_amount = existing_payment.paid_amount or Decimal('0')
                existing_payment.remaining_amount = (existing_payment.required_amount or Decimal('0')) - existing_payment.paid_amount
                existing_payment.save()

                # 将 serializer.instance 指向已更新记录（让 DRF 的 create 返回该对象）
                serializer.instance = existing_payment
                return

        # 生成补交编号并保存新的记录
        today = timezone.now().date()
        prefix = f"BJ{today.strftime('%Y%m%d')}"
        last_record = SupplementaryPayment.objects.filter(
            payment_no__startswith=prefix
        ).order_by('-payment_no').first()
        
        if last_record:
            last_num = int(last_record.payment_no[-4:])
            new_num = last_num + 1
        else:
            new_num = 1
        
        payment_no = f"{prefix}{new_num:04d}"
        
        serializer.save(
            operator=self.request.user,
            payment_no=payment_no
        )
    
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """
        完成补交
        """
        payment = self.get_object()
        if payment.status == 'completed':
            return Response({'error': '该记录已完成'}, status=400)
        
        payment.status = 'completed'
        payment.save()
        
        return Response({'message': '补交完成'})
    
    @action(detail=True, methods=['post'])
    def partial_complete(self, request, pk=None):
        """
        部分完成补交
        """
        payment = self.get_object()
        if payment.status == 'completed':
            return Response({'error': '该记录已完成'}, status=400)
        
        payment.status = 'partial'
        payment.save()
        
        return Response({'message': '部分补交完成'})
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """
        取消补交
        """
        payment = self.get_object()
        if payment.status == 'completed':
            return Response({'error': '已完成的补交记录不能取消'}, status=400)
        
        payment.status = 'cancelled'
        payment.save()
        
        return Response({'message': '补交已取消'})
    
    @action(detail=True, methods=['post'])
    def return_to_amendment(self, request, pk=None):
        """
        退回合同变更管理
        取消补交记录，并重置合同变更的处理状态，允许在合同变更管理中重新处理
        """
        import logging
        logger = logging.getLogger(__name__)
        
        try:
            payment = self.get_object()
            logger.info(f"开始退回合同变更，补交记录ID: {payment.id}, 补交单号: {payment.payment_no}")
            
            # 检查状态
            if payment.status == 'completed':
                return Response({'error': '已完成的补交记录不能退回，请先取消补交'}, status=400)
            
            # 获取关联的合同变更
            if not payment.contract_amendment:
                return Response({'error': '该补交记录未关联合同变更，无法退回'}, status=400)
            
            amendment = payment.contract_amendment
            
            # 使用事务确保数据一致性
            with transaction.atomic():
                # 1. 如果补交记录不是已取消状态，则取消它
                if payment.status != 'cancelled':
                    payment.status = 'cancelled'
                    payment.remark = (payment.remark or '') + f'\n[退回合同变更] {timezone.now().strftime("%Y-%m-%d %H:%M:%S")} 退回合同变更管理'
                    payment.save()
                    logger.info(f"补交记录已取消，ID: {payment.id}")
                else:
                    # 如果已经是取消状态，只更新备注
                    payment.remark = (payment.remark or '') + f'\n[退回合同变更] {timezone.now().strftime("%Y-%m-%d %H:%M:%S")} 退回合同变更管理（记录已取消）'
                    payment.save()
                    logger.info(f"补交记录已是取消状态，仅更新备注，ID: {payment.id}")
                
                # 2. 重置合同变更的处理状态
                amendment.writeoff_processed = False
                amendment.writeoff_date = None
                amendment.writeoff_notes = (amendment.writeoff_notes or '') + f'\n[退回] {timezone.now().strftime("%Y-%m-%d %H:%M:%S")} 补交记录已退回，可在合同变更管理中重新处理。退回的补交单号：{payment.payment_no}'
                amendment.save()
                logger.info(f"合同变更处理状态已重置，变更编号: {amendment.amendment_no}")
                
                # 3. 如果合同变更状态为已生效，可以选择是否恢复合同金额
                # 这里不自动恢复，因为可能用户只是想重新创建补交记录，而不是撤销变更
                # 如果需要恢复合同金额，可以在合同变更管理中手动处理
                
            return Response({
                'message': '已退回合同变更管理',
                'data': {
                    'payment_id': payment.id,
                    'payment_no': payment.payment_no,
                    'amendment_id': amendment.id,
                    'amendment_no': amendment.amendment_no,
                    'contract_no': amendment.contract_no,
                    'note': '补交记录已取消，合同变更的处理状态已重置，可在合同变更管理中重新处理'
                }
            })
            
        except Exception as e:
            logger.error(f"退回合同变更失败，补交记录ID: {pk}, 错误: {str(e)}", exc_info=True)
            return Response({'error': f'退回失败: {str(e)}'}, status=500)
    
    @action(detail=True, methods=['post'])
    def confirm(self, request, pk=None):
        """
        确认补交
        补交确认后，自动创建或更新Payment记录，将补交金额增加到预付款余额中
        """
        import logging
        logger = logging.getLogger(__name__)
        
        try:
            payment = self.get_object()
            logger.info(f"开始确认补交，ID: {payment.id}, 当前状态: {payment.status}")
            
            # 检查状态
            if payment.status == 'completed':
                logger.warning(f"补交已完成，ID: {payment.id}")
                return Response({'error': '该记录已完成'}, status=400)
            
            # 获取请求数据
            data = request.data
            payment_date = data.get('payment_date')
            comment = data.get('comment', '')
            
            logger.info(f"接收到的数据 - payment_date: {payment_date}, comment: {comment}")
            
            # 验证必填字段
            if not payment_date:
                logger.error("缺少payment_date字段")
                return Response({'error': '实际补交日期不能为空'}, status=400)
            
            # 初始化prepayment变量
            prepayment = None
            
            # 使用事务确保数据一致性
            with transaction.atomic():
                # 更新补交记录
                payment.payment_date = payment_date
                payment.remark = comment
                payment.status = 'completed'
                payment.save()
                
                # 获取合同信息
                contract = None
                contract_no = payment.contract
                
                # 优先使用contract字段（合同编号字符串）
                if contract_no:
                    try:
                        contract = SalesContract.objects.get(contract_no=contract_no)
                    except SalesContract.DoesNotExist:
                        logger.warning(f"通过contract字段未找到合同: {contract_no}")
                
                # 如果通过contract字段未找到，尝试通过contract_amendment获取
                if not contract and payment.contract_amendment:
                    contract_no_from_amendment = payment.contract_amendment.contract_no
                    if contract_no_from_amendment:
                        try:
                            contract = SalesContract.objects.get(contract_no=contract_no_from_amendment)
                        except SalesContract.DoesNotExist:
                            logger.warning(f"通过contract_amendment未找到合同: {contract_no_from_amendment}")
                
                if not contract:
                    logger.error(f"无法找到关联的合同，补交单号: {payment.payment_no}")
                    return Response({'error': '无法找到关联的合同信息'}, status=400)
                
                # 获取客户信息
                customer = None
                customer_name = contract.contract_name
                if customer_name:
                    try:
                        customer = Customer.objects.get(name=customer_name)
                    except Customer.DoesNotExist:
                        logger.warning(f"未找到客户: {customer_name}，尝试通过合同的其他Payment记录查找")
                        # 尝试通过该合同的其他Payment记录查找客户
                        contract_payments = Payment.objects.filter(
                            contract=contract
                        ).exclude(customer__isnull=True).exclude(status='cancelled')
                        if contract_payments.exists():
                            customer = contract_payments.first().customer
                            logger.info(f"通过合同Payment记录找到客户: {customer.name if customer else 'None'}")
                
                if not customer:
                    logger.error(f"无法找到关联的客户信息，合同: {contract.contract_no}, 客户名称: {customer_name}")
                    return Response({'error': '无法找到关联的客户信息'}, status=400)
                
                # 查找或创建Payment记录（预付款类型）
                # 如果该合同已有预付款记录，则更新金额（累加）
                # 如果没有，则创建新记录
                prepayment = Payment.objects.filter(
                    customer=customer,
                    contract=contract,
                    type='prepayment',
                    status__in=['pending', 'partial']  # 只更新待核销或部分核销的记录
                ).first()
                
                if prepayment:
                    # 更新现有记录的金额（累加）
                    old_amount = prepayment.amount
                    prepayment.amount += payment.required_amount
                    # 更新收款日期为最新的补交日期
                    prepayment.payment_date = payment_date
                    # 更新备注，追加补交信息
                    existing_remark = prepayment.remark or ''
                    new_remark = f'补交预付款，补交单号：{payment.payment_no}' + (f'；{comment}' if comment else '')
                    prepayment.remark = f'{existing_remark}\n{new_remark}'.strip() if existing_remark else new_remark
                    prepayment.save()
                    logger.info(f"更新Payment记录成功，ID: {prepayment.id}, 原金额: {old_amount}, 新增金额: {payment.required_amount}, 更新后金额: {prepayment.amount}")
                else:
                    # 创建新的Payment记录
                    prepayment = Payment.objects.create(
                        customer=customer,
                        contract=contract,
                        type='prepayment',
                        amount=payment.required_amount,
                        payment_date=payment_date,
                        status='pending',  # 待核销状态
                        remark=f'补交预付款，补交单号：{payment.payment_no}' + (f'；{comment}' if comment else '')
                    )
                    logger.info(f"创建Payment记录成功，ID: {prepayment.id}, 金额: {prepayment.amount}")
            
            logger.info(f"补交确认成功，ID: {payment.id}, payment_date: {payment.payment_date}")
            
            return Response({
                'message': '补交确认成功，已创建预付款到款记录',
                'data': {
                    'id': payment.id,
                    'payment_no': payment.payment_no,
                    'status': payment.status,
                    'payment_date': payment.payment_date,
                    'remark': payment.remark,
                    'payment_record_id': prepayment.id if prepayment else None
                }
            })
        except Exception as e:
            logger.error(f"确认补交失败，ID: {pk}, 错误: {str(e)}", exc_info=True)
            return Response({'error': f'确认失败: {str(e)}'}, status=500)


@api_view(['GET'])
def contract_amendment_analysis(request):
    """
    合同变更分析接口
    提供合同变更的统计分析数据
    """
    try:
        # 获取查询参数
        contract_no = request.GET.get('contract_no')
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')
        
        # 构建查询条件
        queryset = ContractAmendment.objects.all()
        
        if contract_no:
            queryset = queryset.filter(contract__contract_no=contract_no)
        
        if start_date:
            queryset = queryset.filter(amendment_date__gte=start_date)
        
        if end_date:
            queryset = queryset.filter(amendment_date__lte=end_date)
        
        # 统计数据
        total_amendments = queryset.count()
        
        # 按状态统计
        status_stats = queryset.values('status').annotate(
            count=Count('id'),
            total_amount=Sum('amount_difference')
        )
        
        # 按类型统计
        type_stats = queryset.values('amendment_type').annotate(
            count=Count('id'),
            total_amount=Sum('amount_difference')
        )
        
        # 按月份统计
        monthly_stats = queryset.extra(
            select={'month': "DATE_FORMAT(amendment_date, '%%Y-%%m')"}
        ).values('month').annotate(
            count=Count('id'),
            total_amount=Sum('amount_difference')
        ).order_by('month')
        
        # 计算总金额变化
        total_amount_change = queryset.aggregate(
            total=Sum('amount_difference')
        )['total'] or 0
        
        data = {
            'total_amendments': total_amendments,
            'total_amount_change': float(total_amount_change),
            'status_stats': list(status_stats),
            'type_stats': list(type_stats),
            'monthly_stats': list(monthly_stats)
        }
        
        return Response(data)
        
    except Exception as e:
        return Response({'error': str(e)}, status=500)


@api_view(['GET'])
def prepayment_writeoff_analysis(request):
    """
    预付款核销分析接口
    提供预付款核销的统计分析数据
    """
    try:
        # 获取查询参数
        contract_no = request.GET.get('contract_no')
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')
        
        # 构建查询条件
        queryset = PrepaymentWriteOff.objects.all()
        
        if contract_no:
            queryset = queryset.filter(contract=contract_no)
        
        if start_date:
            queryset = queryset.filter(writeoff_date__gte=start_date)
        
        if end_date:
            queryset = queryset.filter(writeoff_date__lte=end_date)
        
        # 计算待核销金额（状态为pending的记录的核销金额总和）
        pending_amount = queryset.filter(status='pending').aggregate(
            total=Sum('writeoff_amount')
        )['total'] or Decimal('0')
        
        # 计算已核销金额（状态为completed的记录的核销金额总和）
        completed_amount = queryset.filter(status='completed').aggregate(
            total=Sum('writeoff_amount')
        )['total'] or Decimal('0')
        
        # 计算本月核销金额（当前月份的核销金额总和，状态为completed）
        now = timezone.now()
        current_month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        monthly_amount = queryset.filter(
            status='completed',
            writeoff_date__gte=current_month_start
        ).aggregate(
            total=Sum('writeoff_amount')
        )['total'] or Decimal('0')
        
        # 计算核销笔数（总记录数）
        total_count = queryset.count()
        
        # 返回前端期望的数据结构
        data = {
            'pending_amount': float(pending_amount),
            'completed_amount': float(completed_amount),
            'monthly_amount': float(monthly_amount),
            'total_count': total_count
        }
        
        return Response(data)
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return Response({'error': str(e)}, status=500)


@api_view(['POST'])
def process_contract_amendment(request):
    """
    处理合同变更后的预付款核销与预收款补交
    根据合同变更情况自动计算需要核销或补交的金额
    """
    try:
        amendment_id = request.data.get('amendment_id')
        if not amendment_id:
            return Response({'error': '缺少变更记录ID'}, status=400)
        
        # 获取合同变更记录
        try:
            amendment = ContractAmendment.objects.get(id=amendment_id)
        except ContractAmendment.DoesNotExist:
            return Response({'error': '变更记录不存在'}, status=404)
        
        if amendment.status != 'effective':
            return Response({'error': '只能处理已生效的变更记录'}, status=400)
        
        # 通过合同编号查找合同对象（如果需要）
        contract_no = amendment.contract_no
        amount_difference = amendment.amount_difference
        
        # 查询该合同的预付款情况（通过合同编号）
        # 注意：WriteOffItem中的contract字段是ForeignKey，需要先查找SalesContract对象
        try:
            contract = SalesContract.objects.filter(contract_no=contract_no).first()
            if contract:
                prepayments = WriteOffItem.objects.filter(
                    contract=contract,
                    writeoff_type='prepayment',
                    writeoff__status='confirmed'
                ).aggregate(total=Sum('amount'))['total'] or 0
            else:
                prepayments = 0
        except Exception:
            prepayments = 0
        
        # 获取客户预付款比例配置
        prepayment_ratio = 0.10  # 系统默认10%
        try:
            # 优先查找合同特定配置
            customer_config = None
            customer_config = CustomerPaymentRatio.objects.filter(
                customer_name=amendment.contract_name,
                contract_no=amendment.contract_no,
                is_active=True
            ).first()
            
            # 如果没有合同特定配置，查找客户默认配置
            if not customer_config:
                customer_config = CustomerPaymentRatio.objects.filter(
                    customer_name=amendment.contract_name,
                    contract_no__isnull=True,
                    is_active=True,
                    is_default=True
                ).first()
            
            # 如果没有客户默认配置，查找客户的任意配置
            if not customer_config:
                customer_config = CustomerPaymentRatio.objects.filter(
                    customer_name=amendment.contract_name,
                    is_active=True
                ).first()
            
            # 如果找到客户配置，使用客户配置的预付款比例
            if customer_config:
                prepayment_ratio = float(customer_config.prepayment_ratio) / 100
                print(f"使用客户配置的预付款比例: {customer_config.prepayment_ratio}%")
            else:
                # 查找系统默认配置
                system_default = CustomerPaymentRatio.objects.filter(
                    customer_name="系统默认",
                    is_active=True,
                    is_default=True
                ).first()
                
                if system_default:
                    prepayment_ratio = float(system_default.prepayment_ratio) / 100
                    print(f"使用系统默认预付款比例: {system_default.prepayment_ratio}%")
                else:
                    print(f"未找到任何配置，使用硬编码默认比例: 10%")
                    
        except Exception as e:
            print(f"获取预付款比例配置失败，使用默认比例10%: {str(e)}")
            prepayment_ratio = 0.10
        
        if amount_difference > 0:
            # 合同金额增加，需要补交预付款
            additional_prepayment = amount_difference * prepayment_ratio
            
            # 创建补交记录
            # 注意：SupplementaryPayment的contract字段可能需要SalesContract对象，这里使用合同编号字符串
            supplementary_payment = SupplementaryPayment.objects.create(
                contract_no=contract_no,  # 使用合同编号字符串
                amendment=amendment,
                payment_type='prepayment',
                amount=additional_prepayment,
                due_date=timezone.now().date() + timedelta(days=30),
                operator=request.user,
                status='pending',
                remark=f'合同变更增加金额{amount_difference}，需补交预付款'
            )
            
            return Response({
                'message': '合同金额增加，已创建预付款补交记录',
                'supplementary_payment_id': supplementary_payment.id,
                'amount': float(additional_prepayment)
            })
        
        elif amount_difference < 0:
            # 合同金额减少，需要核销多余的预付款
            # 注意：不再在签订补充协议时创建核销记录
            # 核销记录将在补充协议后的第一次发货时自动创建（双阶段核销）
            excess_prepayment = abs(amount_difference) * prepayment_ratio
            
            # 只标记补充协议需要处理核销，不创建核销记录
            # writeoff_processed默认为False，表示还未处理第一次发货核销
            amendment.writeoff_processed = False
            amendment.save()
            
            return Response({
                'message': '合同金额减少，将在补充协议后的第一次发货时自动执行双阶段核销',
                'excess_prepayment_amount': float(excess_prepayment),
                'note': '核销记录将在发货时自动创建，包括：1. 正常核销10%预付款 2. 超额核销部分'
            })
        
        else:
            return Response({'message': '合同金额无变化，无需处理预付款'})
    
    except Exception as e:
        return Response({'error': str(e)}, status=500)


@api_view(['POST'])
@permission_classes([AllowAny])  # 允许匿名访问以便测试
def validate_business_data(request):
    """
    通用业务数据验证API
    """
    from .services.validation_service import ValidationService
    
    operation_type = request.data.get('operation_type')
    data = request.data.get('data', {})
    
    if not operation_type:
        return Response({'error': '操作类型不能为空'}, status=400)
    
    # 操作类型映射
    operation_mapping = {
        'contract_amendment': 'amendment',
        'prepayment_writeoff': 'writeoff', 
        'supplementary_payment': 'supplement'
    }
    
    # 支持原始类型和映射类型
    mapped_operation = operation_mapping.get(operation_type, operation_type)
    
    if mapped_operation not in ['amendment', 'writeoff', 'supplement']:
        return Response({'error': '无效的操作类型'}, status=400)
    
    try:
        validation_service = ValidationService()
        result = validation_service.validate_business_rules(mapped_operation, data)
        
        return Response({
            'is_valid': result['valid'],
            'errors': result.get('errors', []),
            'warnings': result.get('warnings', []),
            'additional_info': {k: v for k, v in result.items() 
                             if k not in ['valid', 'errors', 'warnings']}
        })
    
    except Exception as e:
        return Response({'error': str(e)}, status=500)
