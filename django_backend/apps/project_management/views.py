import base64
import datetime
import hashlib
import json
import time

from rest_framework.generics import ListAPIView
import requests
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger

from django.http import HttpResponse, JsonResponse
from django.db import connection, connections
from django.db.models import Q

from .models import *
from .serializers import *
from rest_framework.views import APIView
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.generics import GenericAPIView
from rest_framework.mixins import CreateModelMixin, ListModelMixin, RetrieveModelMixin, UpdateModelMixin, \
    DestroyModelMixin
from rest_framework import viewsets
import datetime


class DateEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, datetime.datetime):
            return obj.strftime('%Y-%m-%d %H:%M:%S')
        else:
            return json.JSONEncoder.default(self, obj)


class Addxm(APIView):
    """
    项目新增
    """

    def post(self, request):
        print('基本数据', request.data)
        # print('应付合同', request.data['dialogtableDataysht'])
        # print('应收合同', request.data['dialogtableDatayfht'])

        # 项目数据添加
        xmnumber = request.data.get('xmnumber')
        if not xmnumber:
             return HttpResponse(json.dumps({'ret': False, 'msg': '项目编号不能为空！'}), content_type="application/json")

        cx1 = Ar_ap_xm.objects.filter(xmnumber=xmnumber)
        if cx1:
            data = {'ret': False, 'msg': '项目编号已存在不可重复添加！'}
            return HttpResponse(json.dumps(data), content_type="application/json")
        else:
            # 处理创建时间
            create_time_str = request.data.get('create_time')
            created_at = datetime.datetime.now()
            if create_time_str:
                try:
                    # 如果只有日期，补充时间
                    if len(create_time_str) == 10:
                        create_time_str += ' 00:00:00'
                    created_at = datetime.datetime.strptime(create_time_str, '%Y-%m-%d %H:%M:%S')
                except ValueError:
                    pass # 格式错误则使用当前时间

            Ar_ap_xm.objects.create(
                xmname=request.data.get('xmname', ''),
                xmnumber=xmnumber,
                xmstatus=request.data.get('xmstatus', '正常'),
                ssbm=request.data.get('ssbm', ''),
                xmtype=request.data.get('xmtype', ''),
                # sjxm=request.data['radio'],
                # sjxmname=request.data['sjxmname'],
                # sjxmnumber=request.data['sjxmnumber'],
                xmgk=request.data.get('xmgk', ''),
                cjr=request.data.get('cjr', ''),
                created_at=created_at,
                status=1,
            )
        data = {'ret': True, 'msg': '项目添加成功！'}
        return HttpResponse(json.dumps(data, cls=DateEncoder), content_type="application/json")


class xm_binding(APIView):
    """本地创建项目和OA项目创建引用关系"""

    def post(self, request):
        sjzxm = request.data['sjzxm']
        oazxm = request.data['oazxm']
        data_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
        print('上级总项目', sjzxm)
        print('OA项目', oazxm)
        cx1 = Ar_ap_zxm.objects.filter(mxmbh=oazxm['mxmbh'], xm_number=sjzxm['sjxmnumber'])
        if cx1:
            data = {'ret': False, 'msg': '此项目关系已存在，不可重复关联！'}
            return HttpResponse(json.dumps(data), content_type="application/json")
        Ar_ap_zxm.objects.create(
            mxmmc=oazxm['mxmmc'],
            mxmbh=oazxm['mxmbh'],
            cjr=oazxm['cjr'],
            create_time=data_time,
            oa_id=oazxm['id'],
            xm_number=sjzxm['sjxmnumber'],
            # mxmid=oazxm['mxmid'],
            modedatacreatedate=oazxm['modedatacreatedate'],
            tbbm=oazxm['tbbm'],
        )
        data = {'ret': True, 'msg': '创建成功！'}
        return HttpResponse(json.dumps(data, cls=DateEncoder), content_type="application/json")


class XmCheck(APIView):
    """
    查询已上传项目
    """

    def get(self, request, pk):
        queryset = Ar_ap_xm.objects.all().order_by('-id')
        # 获取页码参数，默认为第 1 页
        page_number = pk
        # 每页显示的记录数
        per_page = 10
        paginator = Paginator(queryset, per_page)

        try:
            # 获取指定页码的对象列表
            page_obj = paginator.page(page_number)
        except PageNotAnInteger:
            # 如果页码不是整数，默认返回第 1 页
            page_obj = paginator.page(1)
        except EmptyPage:
            # 如果页码超出范围，返回最后一页
            page_obj = paginator.page(paginator.num_pages)
        rows = []
        for item in page_obj:
            rows.append({
                'id': item.id,
                'mxmmc': item.xmname,
                'mxmbh': item.xmnumber,
                'xmstatus': item.xmstatus,
                'ssbm': item.ssbm,
                'xmtype': item.xmtype,
                'sjxm': item.sjxm,
                'sjxmname': item.sjxmname,
                'sjxmnumber': item.sjxmnumber,
                'xmgk': item.xmgk,
                'cjr': item.cjr,
                'create_time': item.created_at,
                'hasChildren': 'true',
            })
        response_data = {
            'total_pages': paginator.num_pages,
            'total_items': paginator.count,
            'current_page': page_obj.number,
            'data': rows
        }

        return HttpResponse(json.dumps(response_data, cls=DateEncoder), content_type="application/json")


class sjxmcheck(ListAPIView):
    """
    查询前端项目绑定OA项目的上级项目弹窗
    """
    serializer_class = CheckAr_ap_xmSerializers

    def get_queryset(self, pk, data):
        queryset = Ar_ap_xm.objects.filter(status=1, xmtype=data).order_by('-id')
        items_per_page = 20
        if not pk:
            pk = 1
        paginator = Paginator(queryset, items_per_page)
        page_obj = paginator.get_page(pk)
        return page_obj

    def get(self, request, pk):
        data = request.GET.get('id')
        page_obj = self.get_queryset(pk, data)
        total = Ar_ap_xm.objects.filter(status=1, xmtype=data).count()
        serializer = self.get_serializer(page_obj, many=True)
        data = {
            'current_page': page_obj.number,
            'total_pages': page_obj.paginator.num_pages,
            'results': serializer.data,
            'total': total,
        }
        return Response(data)


class serachysht(APIView):
    """
    OA销售合同前端应收搜索功能
    """

    def post(self, request):
        htmc = request.data['search']
        data = []
        try:
            with connections['sqlserver_oa_ecology'].cursor() as cursor:
                sql = "SELECT id, htmc, htbh, khqc, khbm, htjbr, szbm, rmbhtjebhs, yhkjermb, ncc_vbillcode, nccdjh FROM uf_xshtxxjmbx WHERE htmc LIKE %s"
                pattern = f"%{htmc}%"
                cursor.execute(sql, (pattern,))
                rows = cursor.fetchall()

                # 遍历结果并打印
                for row in rows:
                    data.append({
                        'id': row[0],
                        'htmc': row[1],
                        'htbh': row[2],
                        'khmc': row[3],
                        'khbh': row[4],
                        'gjr': row[5],
                        'bm': row[6],
                        'htje': row[7],
                        'hkje': row[8],
                        'ncc_vbillcode': row[9],
                        'nccdjh': row[10],
                    })
            return JsonResponse(data, safe=False)
        except Exception as e:
            print(e)
            return JsonResponse({'error': str(e)}, status=500)


class serachyfht(APIView):
    """
    OA采购合同前端应付搜索功能
    """

    def post(self, request):
        htmc = request.data['search']
        data = []
        try:
            with connections['sqlserver_oa_ecology'].cursor() as cursor:
                sql = "SELECT id, htmc, htbh, qyrq, qygys, ywy, ybbhtjehs, fkbl, ncchtbtzj FROM uf_htddtz WHERE htmc LIKE %s"
                pattern = f"%{htmc}%"
                cursor.execute(sql, (pattern,))
                rows = cursor.fetchall()

                # 遍历结果并打印
                for row in rows:
                    data.append({
                        'id': row[0],
                        'htmc': row[1],
                        'htbh': row[2],
                        'htrq': row[3],
                        'gys': row[4],
                        'jbr': row[5],
                        'htje': row[6],
                        'fkje': row[7],
                        'gysbh': '',
                        'bm': '',
                        'ncchtbtzj': row[8],
                    })
            return JsonResponse(data, safe=False)
        except Exception as e:
            print(e)
            return JsonResponse({'error': str(e)}, status=500)


class xmserach(APIView):
    """
    项目搜索
    支持GET和POST方法，用于项目页面的项目信息展示
    """

    def get(self, request):
        """
        GET方法：项目搜索和列表查询
        支持多种查询参数：search, xmstatus, xmtype, ssbm, cjr等
        """
        # 获取查询参数
        search = request.GET.get('search', '')
        xmstatus = request.GET.get('xmstatus', '')
        xmtype = request.GET.get('xmtype', '')
        ssbm = request.GET.get('ssbm', '')
        cjr = request.GET.get('cjr', '')
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 10))
        
        # 构建查询条件
        queryset = Ar_ap_xm.objects.all()
        
        if search:
            queryset = queryset.filter(
                Q(xmname__icontains=search) | Q(xmnumber__icontains=search)
            )
        
        if xmstatus:
            queryset = queryset.filter(xmstatus=xmstatus)
            
        if xmtype:
            queryset = queryset.filter(xmtype=xmtype)
            
        if ssbm:
            queryset = queryset.filter(ssbm__icontains=ssbm)
            
        if cjr:
            queryset = queryset.filter(cjr__icontains=cjr)
        
        # 分页处理
        paginator = Paginator(queryset.order_by('-id'), page_size)
        
        try:
            page_obj = paginator.page(page)
        except PageNotAnInteger:
            page_obj = paginator.page(1)
        except EmptyPage:
            page_obj = paginator.page(paginator.num_pages)
        
        # 构建返回数据
        data = []
        for item in page_obj:
            data.append({
                'id': item.id,
                'xmname': item.xmname,
                'xmnumber': item.xmnumber,
                'xmstatus': item.xmstatus,
                'ssbm': item.ssbm,
                'xmtype': item.xmtype,
                'sjxm': item.sjxm,
                'sjxmname': item.sjxmname,
                'sjxmnumber': item.sjxmnumber,
                'xmgk': item.xmgk,
                'cjr': item.cjr,
                'created_at': item.created_at.strftime('%Y-%m-%d %H:%M:%S') if item.created_at else '',
                'updated_at': item.updated_at.strftime('%Y-%m-%d %H:%M:%S') if item.updated_at else '',
                'is_active': bool(item.is_active),
                'hasChildren': 'true'
            })
        
        # 返回符合API文档格式的响应
        response_data = {
            'code': 200,
            'message': 'success',
            'data': data,
            'pagination': {
                'current_page': page_obj.number,
                'total_pages': paginator.num_pages,
                'total_count': paginator.count,
                'page_size': page_size,
                'has_next': page_obj.has_next(),
                'has_previous': page_obj.has_previous()
            }
        }
        
        return JsonResponse(response_data)

    def post(self, request):
        """
        POST方法：保持原有的POST接口兼容性
        """
        xmname = request.data.get('xmname', '')
        data = []
        xm_data = Ar_ap_xm.objects.filter(xmname__icontains=xmname)

        for item in xm_data:
            data.append({
                'mxmmc': item.xmname,
                'mxmbh': item.xmnumber,
                'xmstatus': item.xmstatus,
                'ssbm': item.ssbm,
                'xmtype': item.xmtype,
                'sjxm': item.sjxm,
                'sjxmname': item.sjxmname,
                'sjxmnumber': item.sjxmnumber,
                'xmgk': item.xmgk,
                'status': item.status,
                'create_time': item.create_time,
                'cjr': item.cjr,
                'hasChildren': 'true'
            })

        return HttpResponse(json.dumps(data), content_type='application/json')


class xsxmsjserach(ListAPIView):
    """
    前端销售项目绑定时选择本地上级项目的查询功能
    """
    serializer_class = CheckAr_ap_xmSerializers

    def get_queryset(self, pk, data):
        queryset = Ar_ap_xm.objects.filter(xmname__icontains=data, xmtype=1).order_by('-id')
        items_per_page = 20
        if not pk:
            pk = 1
        paginator = Paginator(queryset, items_per_page)
        page_obj = paginator.get_page(pk)
        return page_obj

    def get(self, request, pk):
        data = request.GET.get('data')
        print(data)
        page_obj = self.get_queryset(pk, data)
        total = Ar_ap_xm.objects.filter(xmname__icontains=data, xmtype=1).count()
        serializer = self.get_serializer(page_obj, many=True)
        data = {
            'current_page': page_obj.number,
            'total_pages': page_obj.paginator.num_pages,
            'results': serializer.data,
            'total': total,
        }
        return Response(data)


class cgxmcgserach(ListAPIView):
    """
    前端采购项目绑定时选择本地上级项目的查询功能
    """
    serializer_class = CheckAr_ap_xmSerializers

    def get_queryset(self, pk, data):
        queryset = Ar_ap_xm.objects.filter(xmname__icontains=data, xmtype=2).order_by('-id')
        items_per_page = 20
        if not pk:
            pk = 1
        paginator = Paginator(queryset, items_per_page)
        page_obj = paginator.get_page(pk)
        return page_obj

    def get(self, request, pk):
        data = request.GET.get('data')
        print(data)
        page_obj = self.get_queryset(pk, data)
        total = Ar_ap_xm.objects.filter(xmname__icontains=data, xmtype=2).count()
        serializer = self.get_serializer(page_obj, many=True)
        data = {
            'current_page': page_obj.number,
            'total_pages': page_obj.paginator.num_pages,
            'results': serializer.data,
            'total': total,
        }
        return Response(data)


class xsxmoaserach(APIView):
    """
    前端销售项目绑定时选择OA项目的查询功能
    """

    def get(self, request, pk):
        if not pk:
            pk = 1
        page = pk
        page_size = 10
        # 获取前端传来的值
        data = request.GET.get('data')
        query_value = f'%{data}%'
        # 定义一个空列表
        data = []
        result_data = []
        # 初始化 response_data
        response_data = {
            'data': result_data,
            'total_count': 0,
            'total_pages': 0,
            'current_page': page,
            'page_size': page_size
        }
        try:
            with connections['sqlserver_oa_ecology9'].cursor() as cursor:
                sql = "SELECT id, fxmmc, fxmbh, mainid FROM uf_bdfzgxjmb_dt1 WHERE fxmmc LIKE %s"
                cursor.execute(sql, (query_value,))
                rows = cursor.fetchall()
                # 计算分页的起始和结束索引
                start_index = (page - 1) * page_size
                end_index = start_index + page_size

                # 对查询结果进行切片
                paginated_rows = rows[start_index:end_index]
                # 遍历结果并打印
                for row in paginated_rows:
                    sql1 = "SELECT tbbm, tbr, tbrq FROM uf_bdfzgxjmb WHERE id = %s"
                    cursor.execute(sql1, (row[3],))
                    main_data = cursor.fetchall()
                    for item in main_data:
                        data.append({
                            'id': row[0],
                            'mxmmc': row[1],
                            'mxmbh': row[2],
                            'tbbm': item[0],
                            'cjr': item[1],
                            'modedatacreatedate': item[2],
                        })
                    # 计算总记录数和总页数
                    total_count = len(rows)
                    total_pages = (total_count + page_size - 1) // page_size

                    response_data = {
                        'data': data,
                        'total_count': total_count,
                        'total_pages': total_pages,
                        'current_page': page,
                        'page_size': page_size
                    }
            return JsonResponse(response_data)
        except Exception as e:
            print(e)
            return JsonResponse({'error': str(e)}, status=500)


class cgxmoaserach(APIView):
    """
    前端采购项目绑定时选择OA项目的查询功能
    """

    def get(self, request, pk):
        if not pk:
            pk = 1
        page = pk
        page_size = 10
        # 获取前端传来的值
        data = request.GET.get('data')
        query_value = f'%{data}%'
        # 定义一个空列表
        data = []
        result_data = []
        # 初始化 response_data
        response_data = {
            'data': result_data,
            'total_count': 0,
            'total_pages': 0,
            'current_page': page,
            'page_size': page_size
        }
        try:
            with connections['sqlserver_oa_ecology9'].cursor() as cursor:
                sql = "SELECT id, fxmmc, fxmbh, mainid FROM uf_bdfzgxjmb_dt1 WHERE fxmmc LIKE %s"
                cursor.execute(sql, (query_value,))
                rows = cursor.fetchall()
                # 计算分页的起始和结束索引
                start_index = (page - 1) * page_size
                end_index = start_index + page_size

                # 对查询结果进行切片
                paginated_rows = rows[start_index:end_index]
                # 遍历结果并打印
                for row in paginated_rows:
                    sql1 = "SELECT tbbm, tbr, tbrq FROM uf_bdfzgxjmb WHERE id = %s"
                    cursor.execute(sql1, (row[3],))
                    main_data = cursor.fetchall()
                    for item in main_data:
                        data.append({
                            'id': row[0],
                            'mxmmc': row[1],
                            'mxmbh': row[2],
                            'tbbm': item[0],
                            'cjr': item[1],
                            'modedatacreatedate': item[2],
                        })
                    # 计算总记录数和总页数
                    total_count = len(rows)
                    total_pages = (total_count + page_size - 1) // page_size

                    response_data = {
                        'data': data,
                        'total_count': total_count,
                        'total_pages': total_pages,
                        'current_page': page,
                        'page_size': page_size
                    }
            return JsonResponse(response_data)
        except Exception as e:
            print(e)
            return JsonResponse({'error': str(e)}, status=500)


class zxm(APIView):
    """
    查询本地数据库获得子项目信息，点击页面的二级展开查询OA数据的项目信息结构
    """

    def get(self, request):
        xmbh = request.query_params.get('data')
        if not xmbh:
            return JsonResponse({'error': '参数错误'}, status=400)
        data = []
        cx1 = Ar_ap_zxm.objects.filter(xm_number=xmbh)
        # 从本地数据查找本地项目和OA项目关联的项目信息
        if cx1:
            for item in cx1:
                data.append({
                    'id': item.id,
                    'mxmid': item.mxmid,
                    'mxmmc': item.mxmmc,
                    'mxmbh': item.mxmbh,
                    'cjr': item.cjr,
                    'create_time': item.modedatacreatedate,
                    'ssbm': item.tbbm,
                    'hasChildren': 'true',  # 无限展开子项目
                })
            return HttpResponse(json.dumps(data), content_type='application/json')

        else:
            try:
                with connections['sqlserver_oa_ecology9'].cursor() as cursor:
                    sql = "SELECT id,zxmmc,zxmbh FROM uf_bdfzgxjmb_dt1 WHERE fxmbh = %s"
                    print('xmbh', xmbh)
                    cursor.execute(sql, (xmbh,))
                    rows = cursor.fetchall()
                    if rows:
                        # 遍历结果并打印
                        for row in rows:
                            data.append({
                                'id': row[0],
                                'mxmmc': row[1],
                                'mxmbh': row[2],
                                'hasChildren': 'true',  # 无限展开子项目
                            })
                        return HttpResponse(json.dumps(data), content_type='application/json')

                    else:
                        # 查询OA项目和子项目信息
                        with connections['sqlserver_oa_ecology9'].cursor() as cursor:
                            sql = "SELECT id,sxmmc,sxmbm FROM uf_bdfzgxjmb_dt2 WHERE zxmbm = %s"
                            cursor.execute(sql, (xmbh,))
                            zdata = cursor.fetchall()
                            for row in zdata:
                                data.append({
                                    'id': row[0],
                                    'mxmmc': row[1],
                                    'mxmbh': row[2],
                                    'hasChildren': 'true',  # 无限展开子项目
                                })
                            return HttpResponse(json.dumps(data), content_type='application/json')
            except Exception as e:
                print('错误：', e)
                return JsonResponse({'error': str(e)}, status=500)


class oaxmcheck(APIView):
    """查询OA正式系统得父项目信息"""

    def get(self, request, pk):
        if not pk:
            pk = 1
        page = pk
        page_size = 10

        data = []
        try:
            with connections['sqlserver_oa_ecology9'].cursor() as cursor:
                sql = "SELECT id, fxmmc, fxmbh, mainid FROM uf_bdfzgxjmb_dt1"
                cursor.execute(sql)
                rows = cursor.fetchall()
                # 计算分页的起始和结束索引
                start_index = (page - 1) * page_size
                end_index = start_index + page_size

                # 对查询结果进行切片
                paginated_rows = rows[start_index:end_index]
                # 遍历结果并打印
                for row in paginated_rows:
                    sql1 = "SELECT tbbm, tbr, tbrq FROM uf_bdfzgxjmb WHERE id = %s"
                    cursor.execute(sql1, (row[3],))
                    main_data = cursor.fetchall()
                    for item in main_data:
                        data.append({
                            'id': row[0],
                            'mxmmc': row[1],
                            'mxmbh': row[2],
                            'tbbm': item[0],
                            'cjr': item[1],
                            'modedatacreatedate': item[2],
                        })
                    # 计算总记录数和总页数
                    total_count = len(rows)
                    total_pages = (total_count + page_size - 1) // page_size

                    response_data = {
                        'data': data,
                        'total_count': total_count,
                        'total_pages': total_pages,
                        'current_page': page,
                        'page_size': page_size
                    }
            return JsonResponse(response_data)
        except Exception as e:
            print(e)
            return JsonResponse({'error': str(e)}, status=500)


class xmbddata(APIView):
    """项目绑定页的树形展开项目数据"""

    def get(self, request):
        """查询本地项目表数据"""
        xmtype = request.GET.get('data')
        data = []
        cx1 = Ar_ap_xm.objects.filter(xmtype=xmtype)
        for item in cx1:
            data.append({
                'xmname': item.xmname,
                'xmnumber': item.xmnumber,
                'children': self.build_children(item.xmnumber),
            })
        return JsonResponse(data, safe=False)

    def build_children(self, parent_menu):
        """本地获取子项目，在OA中是父项目"""
        children = []
        sub_menus = Ar_ap_zxm.objects.filter(xm_number=parent_menu)
        for sub_menu in sub_menus:
            sub_menu_data = {
                'xmnumber': sub_menu.mxmbh,
                'xmname': sub_menu.mxmmc,
                'children': self.oa_zi_children(sub_menu.mxmbh)
            }
            children.append(sub_menu_data)
        return children

    def oa_zi_children(self, parent_menu):
        """获取OA子项目信息,应收应付孙项目"""
        children = []
        with connections['sqlserver_oa_ecology9'].cursor() as cursor:
            sql = "SELECT id, zxmmc, zxmbh FROM uf_bdfzgxjmb_dt1 WHERE fxmbh =  %s"
            cursor.execute(sql, (parent_menu,))
            cx1 = cursor.fetchall()
            for item in cx1:
                sub_menu_data = {
                    'id': item[0],
                    'xmname': item[1],
                    'xmnumber': item[2],
                    'children': self.oa_song_children(item[2]),
                }
                children.append(sub_menu_data)
            return children

    def oa_song_children(self, parent_menu):
        """获取OA孙项目信息，应收应付系统孙项目的下级项目"""
        children = []
        with connections['sqlserver_oa_ecology9'].cursor() as cursor:
            sql = "SELECT id, sxmmc, sxmbm FROM uf_bdfzgxjmb_dt2 WHERE zxmbm =  %s"
            cursor.execute(sql, (parent_menu,))
            cx1 = cursor.fetchall()
            for row in cx1:
                sub_menu_data = {
                    'id': row[0],
                    'xmname': row[1],
                    'xmnumber': row[2],
                }
                children.append(sub_menu_data)
            return children


class oaxshtcheck(APIView):
    """查询OA项目下绑定的销售合同信息,订单信息，ncc出库信息"""

    def post(self, request):
        xmbh = request.data['xmbh']

        with connections['sqlserver_oa_ecology9'].cursor() as cursor:
            sql = "SELECT xshth,xshtbtzj,xshtgjxmmc,xshtgjxmbh,xshtmc,xshtyxmgl,sfnbdb,xshtgjxmoaxtzid,qyzt,qyztnccywdybm,khmc,khnccbm,ywy,ywyszbm,ywyszbmnccbm,hjzsl,hjfsl,rmbhtjehs,rmbhtjebhs,bbhtjehs,bbhtjebhs,djjz,ywjz,qyrq FROM uf_xshtygjxmgljmb WHERE xshtgjxmbh =  %s"
            cursor.execute(sql, (xmbh,))
            cx1 = cursor.fetchall()

            if cx1:
                data = self.count_data(xmbh)
                return JsonResponse(data, safe=False)
            else:
                data = self.data_collect(xmbh)
                return JsonResponse(data, safe=False)

    def data_collect(self, xmbh):
        """汇总项目统计信息"""
        data = []  # 合同信息
        order = []  # 订单信息
        ncc_data = {
            'sfsl': 0,
            'sfzsl': 0,
        }  # ncc出库信息
        # 初始化变量名称
        sum_dict = {
            'hjzsl': 0,
            'hjfsl': 0,
            'rmbhtjehs': 0,
            'rmbhtjebhs': 0,
            'bbhtjebhs': 0,
            'bbhtjehs': 0,
            'sfsl': 0,
            'sfzsl': 0,
        }
        cx1 = Ar_ap_zxm.objects.filter(xm_number=xmbh)
        if cx1:
            for item in cx1:
                with connections['sqlserver_oa_ecology9'].cursor() as cursor:
                    sql = "SELECT xshth,xshtbtzj,xshtgjxmmc,xshtgjxmbh,xshtmc,xshtyxmgl,sfnbdb,xshtgjxmoaxtzid,qyzt,qyztnccywdybm,khmc,khnccbm,ywy,ywyszbm,ywyszbmnccbm,hjzsl,hjfsl,rmbhtjehs,rmbhtjebhs,bbhtjehs,bbhtjebhs,djjz,ywjz,qyrq FROM uf_xshtygjxmgljmb WHERE xshtgjxmbh =  %s"
                    cursor.execute(sql, (item.mxmbh,))
                    cx1 = cursor.fetchall()
                    for item in cx1:
                        # 查询OA订单信息
                        sql_order = "SELECT sum(zsl),sum(fsl),sum(zwsdj),sum(zhsdj),sum(fwsdj),sum(fhsdj),sum(bjdwsl),sum(jshj) FROM uf_xskjddjmb WHERE htbhwb = %s"
                        cursor.execute(sql_order, (item[0],))
                        order_data = cursor.fetchall()
                        ddzsl, ddfsl, zwsdj, zhsdj, fwsdj, fhsdj, bjdwsl, jshj = order_data[0]
                        order = {
                            'ddzsl': ddzsl,
                            'ddfsl': ddfsl,
                            'zwsdj': zwsdj,
                            'zhsdj': zhsdj,
                            'fwsdj': fwsdj,
                            'fhsdj': fhsdj,
                            'bjdwsl': bjdwsl,
                            'jshj': jshj,
                        }

                        # 查询NCC出库信息
                        with connections['oracle_ncc'].cursor() as ncc:
                            sql_ncc = "SELECT 物料编码,物料名称,CAST(实发数量 AS INTEGER) AS 实发数量,CAST(实发主数量 AS INTEGER) AS 实发主数量 FROM VIEW_NCC_XSCK_CS WHERE 销售合同号 = :param;"
                            param = {'param': str(item[0])}
                            ncc.execute(sql_ncc, param)
                            ncc_ck_data = ncc.fetchall()
                            for row in ncc_ck_data:
                                ncc_data['sfsl'] += row[2]
                                ncc_data['sfzsl'] += row[3]

                        # 组装合同汇总信息
                        sum_dict['hjzsl'] += item[15]
                        sum_dict['hjfsl'] += item[16]
                        sum_dict['rmbhtjehs'] += item[17]
                        sum_dict['rmbhtjebhs'] += item[18]
                        sum_dict['bbhtjebhs'] += item[19]
                        sum_dict['bbhtjehs'] += item[20]
                        sum_dict['sfsl'] = ncc_data['sfsl']
                        sum_dict['sfzsl'] = ncc_data['sfzsl']

            data = {'status': True, 'flage': '2', 'data': data, 'order': order, 'sum_dict': sum_dict,
                    'ncc_data': ncc_data}
            return data
        else:
            data = {'status': False, 'flage': '2', 'msg': '该项目下没有合同信息'}
            return data

    def count_data(self, xmbh):
        """通过OA项目编号获取项目下的合同信息，并统计合同，订单，ncc出库信息"""
        data = []  # 合同信息
        # 初始化变量名称
        sum_dict = {
            'hjzsl': 0,
            'hjfsl': 0,
            'rmbhtjehs': 0,
            'rmbhtjebhs': 0,
            'bbhtjebhs': 0,
            'bbhtjehs': 0,
            'sfsl': 0,
            'sfzsl': 0,
        }

        # 查询前端传来得项目编号下得所有OA合同信息
        with connections['sqlserver_oa_ecology9'].cursor() as cursor:
            hth_sql = "SELECT xshth,xshtgjxmmc,xshtbtzj FROM uf_xshtygjxmgljmb WHERE xshtgjxmbh =  %s"
            cursor.execute(hth_sql, (xmbh,))
            cx1 = cursor.fetchall()
            for item_hth in cx1:
                sql = "SELECT htbh,htmc,khqc,htjbr,qyrq,ywjz,htjehs,rmbhtjebhs,bbhtjehs,bbhtjebhs, djjz,hjws,hjfsl,id FROM uf_xshtxxjmbx WHERE htbh =  %s"
                cursor.execute(sql, (item_hth[0],))
                # sql = "SELECT xshth,xshtbtzj,xshtgjxmmc,xshtmc,khmc,ywy,qyrq,ywjz,rmbhtjehs,rmbhtjebhs,bbhtjehs,bbhtjebhs, djjz,hjzsl,hjfsl FROM uf_xshtygjxmgljmb WHERE xshtgjxmbh =  %s"
                # cursor.execute(sql, (xmbh,))
                cx2 = cursor.fetchall()

                customer_id_candidates = set()
                hrm_id_candidates = set()
                for row in cx2:
                    try:
                        customer_id_candidates.add(int(row[2]))
                    except Exception:
                        pass
                    try:
                        hrm_id_candidates.add(int(row[3]))
                    except Exception:
                        pass

                customer_name_map = self._fetch_customer_name_map(customer_id_candidates)
                hrm_name_map = self._fetch_hrmresource_name_map(hrm_id_candidates)

                for item in cx2:
                    #查询合同明细表1的数据
                    mxb_sql1 = "SELECT zjldj,dj,rmbdjhs,rmbdjbhs,gg,xh FROM uf_xshtxxjmbx_dt1 WHERE mainid =  %s"
                    cursor.execute(mxb_sql1, (item[13],))
                    dt1 = cursor.fetchall()
                    bbdjhs = ''
                    bbdjbhs = ''
                    rmbdjhs = ''
                    rmbdjbhs = ''
                    gg = ''
                    xh = ''
                    for item_dt1 in dt1:
                        bbdjhs = item_dt1[0],
                        bbdjbhs = item_dt1[1],
                        rmbdjhs = item_dt1[2],
                        rmbdjbhs = item_dt1[3]
                        gg = item_dt1[4],
                        xh = item_dt1[5]
                    # 查询合同明细表3的数据
                    mxb_sql3 = "SELECT kxmc,fkbl FROM uf_xshtxxjmbx_dt3 WHERE mainid =  %s"
                    cursor.execute(mxb_sql3, (item[13],))
                    dt3 = cursor.fetchall()
                    kxmc = ''
                    fkbl = ''
                    for item_mxb in dt3:
                        kxmc = item_mxb[0],
                        fkbl = item_mxb[1]
                    # 查询NCC订单信息
                    with connections['oracle_ncc'].cursor() as ncc:
                        sql_ncc = "SELECT 实发数量,实发主数量 FROM VIEW_NCC_XSCK_CS WHERE 销售合同号 = :param;"
                        param = {'param': str(item[0])}
                        ncc.execute(sql_ncc, param)
                        order_data = ncc.fetchall()
                        for key in order_data:
                            # 去掉数据后边自动加的多余0
                            formatted_result0 = (
                                "{:f}".format(key[0]).rstrip('0').rstrip('.')
                                if key[0] is not None
                                else ''
                            )
                            formatted_result1 = (
                                "{:f}".format(key[1]).rstrip('0').rstrip('.')
                                if key[1] is not None
                                else ''
                            )
                            # 组装合同信息
                            raw_customer_id = item[2]
                            raw_hrm_id = item[3]
                            customer_name = customer_name_map.get(int(raw_customer_id), raw_customer_id) if str(raw_customer_id).isdigit() else raw_customer_id
                            hrm_name = hrm_name_map.get(int(raw_hrm_id), raw_hrm_id) if str(raw_hrm_id).isdigit() else raw_hrm_id

                            data.append({
                                'xshth': item[0],
                                'xshtgjxmmc': item_hth[1],
                                'xshtmc': item[1],
                                'khmc': customer_name,
                                'ywy': hrm_name,
                                'qyrq': item[4],
                                'ywjz': item[5],
                                'rmbhtjehs': item[6],
                                'rmbhtjebhs': item[7],
                                'bbhtjehs': item[8],
                                'bbhtjebhs': item[9],
                                'djjz': item[10],
                                'hjzsl': item[11],
                                'hjfsl': item[12],
                                'sfsl': formatted_result0,
                                'sfzsl': formatted_result1,
                                'gg':gg,
                                'xh': xh,
                                'kxmc': kxmc,
                                'fkbl': fkbl,
                                'bbdjhs' : bbdjhs,
                                'bbdjbhs' : bbdjbhs,
                                'rmbdjhs' : rmbdjhs,
                                'rmbdjbhs': rmbdjbhs,
                            })

                            # 组装合同汇总信息
                            sum_dict['hjzsl'] += item[11]
                            sum_dict['hjfsl'] += item[12]
                            sum_dict['rmbhtjehs'] += item[6]
                            sum_dict['rmbhtjebhs'] += item[7]
                            sum_dict['bbhtjebhs'] += item[8]
                            sum_dict['bbhtjehs'] += item[9]
                            sum_dict['sfsl'] += int(key[0])
                            sum_dict['sfzsl'] += int(key[1])

            data = {'status': True, 'flage': '1', 'data': data, 'sum_dict': sum_dict}
            return data

    def _fetch_customer_name_map(self, customer_ids):
        if not customer_ids:
            return {}
        ids_list = sorted(set(customer_ids))
        placeholders = ",".join(["%s"] * len(ids_list))
        sql = f"SELECT id, khqc FROM uf_khxxxz WHERE id IN ({placeholders})"
        with connections['sqlserver_oa_ecology9'].cursor() as cursor:
            cursor.execute(sql, tuple(ids_list))
            rows = cursor.fetchall()
        return {int(row[0]): row[1] for row in rows if row and row[0] is not None}

    def _fetch_hrmresource_name_map(self, hrm_ids):
        if not hrm_ids:
            return {}
        ids_list = sorted(set(hrm_ids))
        placeholders = ",".join(["%s"] * len(ids_list))
        sql = f"SELECT id, lastname FROM HrmResource WHERE id IN ({placeholders})"
        with connections['sqlserver_oa_ecology9'].cursor() as cursor:
            cursor.execute(sql, tuple(ids_list))
            rows = cursor.fetchall()
        return {int(row[0]): row[1] for row in rows if row and row[0] is not None}


class oacghtcheck(APIView):
    """查询OA项目下绑定的采购合同信息,订单信息，ncc出库信息"""

    def post(self, request):
        xmbh = request.data['xmbh']

        with connections['sqlserver_oa_ecology9'].cursor() as cursor:
            sql = "SELECT cghth,cghtbtzj,cghtgjxmmc,cghtgjxmbh,cghtmc,cghtyxmgl,sfnbdb,cghtgjxmoaxtzid,qyzt,qyztnccywdybm,gysmc,gysnccbm,ywy,ywyszbm,ywyszbmnccbm,hjzsl,hjfsl,rmbhtjehs,rmbhtjebhs,bbhtjehs,bbhtjebhs,djjz,qyrq FROM uf_cghtygjxmgljmb WHERE cghtgjxmbh =  %s"
            cursor.execute(sql, (xmbh,))
            cx1 = cursor.fetchall()
            if cx1:
                data = self.count_data(xmbh)
                return JsonResponse(data, safe=False)
            else:
                data = self.data_collect(xmbh)
                return JsonResponse(data, safe=False)

    def data_collect(self, xmbh):
        """汇总项目统计信息"""
        data = []  # 合同信息
        order = []  # 订单信息
        ncc_data = {
            'sfsl': 0,
            'sfzsl': 0,
        }  # ncc出库信息
        # 初始化变量名称
        sum_dict = {
            'hjzsl': 0,
            'hjfsl': 0,
            'rmbhtjehs': 0,
            'rmbhtjebhs': 0,
            'bbhtjebhs': 0,
            'bbhtjehs': 0,
        }

        cx1 = Ar_ap_zxm.objects.filter(xm_number=xmbh)
        if cx1:
            for item in cx1:
                with connections['sqlserver_oa_ecology9'].cursor() as cursor:
                    sql = "SELECT cghth,cghtbtzj,cghtgjxmmc,cghtgjxmbh,cghtmc,cghtyxmgl,sfnbdb,cghtgjxmoaxtzid,qyzt,qyztnccywdybm,gysmc,gysnccbm,ywy,ywyszbm,ywyszbmnccbm,hjzsl,hjfsl,rmbhtjehs,rmbhtjebhs,bbhtjehs,bbhtjebhs,djjz,qyrq FROM uf_cghtygjxmgljmb WHERE cghtgjxmbh =  %s"
                    cursor.execute(sql, (item.mxmbh,))
                    cx1 = cursor.fetchall()
                    for item in cx1:
                        # 查询OA订单信息
                        sql_order = "SELECT sum(zsl),sum(fsl),sum(zwsdj),sum(zhsdj),sum(fwsdj),sum(fhsdj),sum(bjdwsl),sum(jshj) FROM uf_xskjddjmb WHERE htbhwb = %s"
                        cursor.execute(sql_order, (item[0],))
                        order_data = cursor.fetchall()
                        ddzsl, ddfsl, zwsdj, zhsdj, fwsdj, fhsdj, bjdwsl, jshj = order_data[0]
                        order = {
                            'ddzsl': ddzsl,
                            'ddfsl': ddfsl,
                            'zwsdj': zwsdj,
                            'zhsdj': zhsdj,
                            'fwsdj': fwsdj,
                            'fhsdj': fhsdj,
                            'bjdwsl': bjdwsl,
                            'jshj': jshj,
                        }

                        # 查询NCC出库信息
                        with connections['oracle_ncc'].cursor() as ncc:
                            sql_ncc = "SELECT 物料编码,物料名称,CAST(实发数量 AS INTEGER) AS 实发数量,CAST(实发主数量 AS INTEGER) AS 实发主数量 FROM VIEW_NCC_XSCK_CS WHERE 销售合同号 = :param;"
                            param = {'param': str(item[0])}
                            ncc.execute(sql_ncc, param)
                            ncc_ck_data = ncc.fetchall()
                            for row in ncc_ck_data:
                                ncc_data['sfsl'] += row[2]
                                ncc_data['sfzsl'] += row[3]

                        # 组装合同汇总信息
                        sum_dict['hjzsl'] += item[15]
                        sum_dict['hjfsl'] += item[16]
                        sum_dict['rmbhtjehs'] += item[17]
                        sum_dict['rmbhtjebhs'] += item[18]
                        sum_dict['bbhtjebhs'] += item[20]
                        sum_dict['bbhtjehs'] += item[19]

            data = {'status': True, 'flage': '2', 'data': data, 'order': order, 'sum_dict': sum_dict,
                    'ncc_data': ncc_data}
            return data
        else:
            data = {'status': False, 'flage': '2', 'msg': '该项目下没有合同信息'}
            return data

    # else:
    #     data = {'status':False,'flage': '2','msg':'该项目下没有合同信息'}
    #     return data

    def count_data(self, xmbh):
        """通过OA项目编号获取项目下的合同信息，并统计合同，订单，ncc出库信息"""
        data = []  # 合同信息
        order = []  # 订单信息
        ncc_data = {
            'sfsl': 0,
            'sfzsl': 0,
        }  # ncc出库信息
        # 初始化变量名称
        sum_dict = {
            'hjzsl': 0,
            'hjfsl': 0,
            'rmbhtjehs': 0,
            'rmbhtjebhs': 0,
            'bbhtjebhs': 0,
            'bbhtjehs': 0,
        }
        # 查询前端传来得项目编号下得所有OA合同信息
        with connections['sqlserver_oa_ecology9'].cursor() as cursor:
            sql = "SELECT cghth,cghtbtzj,cghtgjxmmc,cghtgjxmbh,cghtmc,cghtyxmgl,sfnbdb,cghtgjxmoaxtzid,qyzt,qyztnccywdybm,gysmc,gysnccbm,ywy,ywyszbm,ywyszbmnccbm,hjzsl,hjfsl,rmbhtjehs,rmbhtjebhs,bbhtjehs,bbhtjebhs,djjz,qyrq FROM uf_cghtygjxmgljmb WHERE cghtgjxmbh =  %s"
            cursor.execute(sql, (xmbh,))
            cx1 = cursor.fetchall()

            for item in cx1:
                # 查询OA订单信息
                sql_order = "SELECT sum(zsl),sum(fsl) FROM uf_cgddtz WHERE htbh = %s"
                cursor.execute(sql_order, (item[0],))
                order_data = cursor.fetchall()
                ddzsl, ddfsl = order_data[0]
                order = {
                    'ddzsl': ddzsl,
                    'ddfsl': ddfsl,
                }

                # 查询NCC出库信息
                # with connections['oracle_ncc'].cursor() as ncc:
                #     sql_ncc = "SELECT 物料编码,物料名称,CAST(实发数量 AS INTEGER) AS 实发数量,CAST(实发主数量 AS INTEGER) AS 实发主数量 FROM VIEW_NCC_XSCK_CS WHERE 销售合同号 = :param;"
                #     param = {'param': str(item[0])}
                #     ncc.execute(sql_ncc, param)
                #     ncc_ck_data = ncc.fetchall()
                #     for row in ncc_ck_data:
                #         ncc_data['sfsl'] += row[2]
                #         ncc_data['sfzsl'] += row[3]

                # 组装合同汇总信息
                sum_dict['hjzsl'] += item[15]
                sum_dict['hjfsl'] += item[16]
                sum_dict['rmbhtjehs'] += item[17]
                sum_dict['rmbhtjebhs'] += item[18]
                sum_dict['bbhtjebhs'] += item[20]
                sum_dict['bbhtjehs'] += item[19]

                # 组装合同信息
                data.append({
                    'xshth': item[0],
                    'xshtbtzj': item[1],
                    'xshtgjxmmc': item[2],
                    'xshtgjxmbh': item[3],
                    'xshtmc': item[4],
                    'xshtyxmgl': item[5],
                    'sfnbdb': item[6],
                    'xshtgjxmoaxtzid': item[7],
                    'qyzt': item[8],
                    'qyztnccywdybm': item[9],
                    'khmc': item[10],
                    'khnccbm': item[11],
                    'ywy': item[12],
                    'ywyszbm': item[13],
                    'ywyszbmnccbm': item[14],
                    'hjzsl': item[15],
                    'hjfsl': item[16],
                    'rmbhtjehs': item[17],
                    'rmbhtjebhs': item[18],
                    'bbhtjehs': item[19],
                    'bbhtjebhs': item[20],
                    'djjz': item[21],
                    'ywjz': item[22],
                    'qyrq': item[23],
                })
            data = {'status': True, 'flage': '1', 'data': data, 'order': order, 'sum_dict': sum_dict,
                    'ncc_data': ncc_data}
            return data


class oakhdata(APIView):
    """OA客户属于国内销售部门的信息查询"""

    def get(self, request):
        """
        GET方法：获取OA客户信息
        支持查询参数：username - 用户名（可选，默认返回所有权限数据）
        """
        username = request.GET.get('username')
        
        # 如果没有提供username参数，返回默认的所有数据（权限级别0）
        if not username:
            data = [{
                'khbm': '123',
                'khqc': '国内销售客户',
                'children': self.oa_gnxs_kh(45)
            }]
            data.append({
                'khbm': '456',
                'khqc': '国际销售客户',
                'children': self.oa_gnxs_kh(44)
            })
            return JsonResponse(data, safe=False)
        
        # 如果提供了username参数，根据用户权限返回数据
        try:
            qx = Ar_ap_login.objects.get(username=username).status
        except Ar_ap_login.DoesNotExist:
            return JsonResponse({'error': '用户不存在'}, status=404)
        
        if qx == '0':
            data = [{
                'khbm': '123',
                'khqc': '国内销售客户',
                'children': self.oa_gnxs_kh(45)
            }]
            data.append({
                'khbm': '456',
                'khqc': '国际销售客户',
                # 'children': self.oa_gnxs_kh(44)
            })
            return JsonResponse(data, safe=False)
        elif qx == '1':
            data = [{
                'khbm': '123',
                'khqc': '国内销售客户',
                'children': self.oa_gnxs_kh(45)
            }]
            return JsonResponse(data, safe=False)
        elif qx == '2':
            data = [{
                'khbm': '456',
                'khqc': '国际销售客户',
                'children': self.oa_gnxs_kh(44)
            }]
            return JsonResponse(data, safe=False)
        else:
            # 如果权限状态不在预期范围内，返回默认数据
            data = [{
                'khbm': '123',
                'khqc': '国内销售客户',
                'children': self.oa_gnxs_kh(45)
            }]
            return JsonResponse(data, safe=False)

    def post(self, request):
        username = request.data['username']
        qx = Ar_ap_login.objects.get(username=username).status
        if qx == '0':
            data = [{
                'khbm': '123',
                'khqc': '国内销售客户',
                'children': self.oa_gnxs_kh(45)
            }]
            data.append({
                'khbm': '456',
                'khqc': '国际销售客户',
                # 'children': self.oa_gnxs_kh(44)
            })
            return HttpResponse(json.dumps(data), content_type="application/json")
        elif qx == '1':
            data = [{
                'khbm': '123',
                'khqc': '国内销售客户',
                'children': self.oa_gnxs_kh(45)
            }]
            return HttpResponse(json.dumps(data), content_type="application/json")
        elif qx == '2':
            data = [{
                'khbm': '456',
                'khqc': '国际销售客户',
                'children': self.oa_gnxs_kh(44)
            }]
            return HttpResponse(json.dumps(data), content_type="application/json")

    def oa_gnxs_kh(self, parent_menu):
        children = []
        cx1 = Ar_ap_gnjtkh.objects.all()
        for item in cx1:
            sub_menu_data = {
                'khbm': item.khcode,
                'khqc': item.khname,
                'children': self.oakh_children(item.khcode),
            }
            children.append(sub_menu_data)
        return children

    def oakh_children(self, parent_menu):
        children = []
        cx1 = Ar_ap_jtkh_oakh.objects.filter(jtkhcode=parent_menu)
        for item in cx1:
            sub_menu_data = {
                'khbm': item.oakhcode,
                'khqc': item.oakhname,
            }
            children.append(sub_menu_data)
        return children



class khcxht(APIView):
    """根据客户编码查询统计已绑定项目的合同信息，订单信息，出库信息"""

    def post(self, request):
        khbm = request.data['khbm']
        khqc = request.data['khqc']
        if khbm == '123' or khbm == '456':
            data = {'status': '3', }
            return JsonResponse(data, safe=False)

        with connections['sqlserver_oa_ecology9'].cursor() as cursor:
            sql = "SELECT * FROM uf_xshtygjxmgljmb WHERE khnccbm =  %s"
            cursor.execute(sql, (khbm,))
            cx1 = cursor.fetchall()
            if cx1:
                data = self.count_data(khbm)
                return JsonResponse(data, safe=False)
            else:
                data = {'status': '2', 'msg': '该客户下没有已绑定项目的合同'}
                return JsonResponse(data, safe=False)


    def count_data(self, khbm):
        """通过OA项目编号获取项目下的合同信息，并统计合同，订单，ncc出库信息"""
        data = []  # 合同信息
        # 初始化变量名称
        sum_dict = {
            'hjzsl': 0,
            'hjfsl': 0,
            'rmbhtjehs': 0,
            'rmbhtjebhs': 0,
            'bbhtjebhs': 0,
            'bbhtjehs': 0,
            'sfsl': 0,
            'sfzsl': 0,
        }
        kh_id = self.khbm_name(khbm)
        # 查询前端传来得项目编号下得所有OA合同信息
        with connections['sqlserver_oa_ecology9'].cursor() as cursor:
            xm_sql = "SELECT xshth,xshtgjxmmc,xshtgjxmbh FROM uf_xshtygjxmgljmb WHERE khmc =  %s"
            cursor.execute(xm_sql, (kh_id,))
            xm_cx_data = cursor.fetchall()

            for item_cx_data in xm_cx_data:
                xmmc = item_cx_data[1]
                xmbm = item_cx_data[2]
                sql = "SELECT htbh,htmc,khqc,htjbr,qyrq,ywjz,htjehs,rmbhtjebhs,bbhtjehs,bbhtjebhs, djjz,hjws,hjfsl,id FROM uf_xshtxxjmbx WHERE htbh = %s"
                cursor.execute(sql, (item_cx_data[0],))
                cx2 = cursor.fetchall()
                for item in cx2:
                    #查询合同明细表1的数据
                    mxb_sql1 = "SELECT zjldj,dj,rmbdjhs,rmbdjbhs,gg,xh FROM uf_xshtxxjmbx_dt1 WHERE mainid =  %s"
                    cursor.execute(mxb_sql1, (item[13],))
                    dt1 = cursor.fetchall()
                    bbdjhs = ''
                    bbdjbhs = ''
                    rmbdjhs = ''
                    rmbdjbhs = ''
                    gg = ''
                    xh = ''
                    for item_dt1 in dt1:
                        bbdjhs = item_dt1[0],
                        bbdjbhs = item_dt1[1],
                        rmbdjhs = item_dt1[2],
                        rmbdjbhs = item_dt1[3]
                        gg = item_dt1[4],
                        xh = item_dt1[5]
                    # 查询合同明细表3的数据
                    mxb_sql3 = "SELECT kxmc,fkbl FROM uf_xshtxxjmbx_dt3 WHERE mainid =  %s"
                    cursor.execute(mxb_sql3, (item[13],))
                    dt3 = cursor.fetchall()
                    kxmc = ''
                    fkbl = ''
                    for item_mxb in dt3:
                        kxmc = item_mxb[0],
                        fkbl = item_mxb[1]
                    # 查询NCC订单信息
                    sfsl = ''
                    sfzsl = ''
                    with connections['oracle_ncc'].cursor() as ncc:
                        sql_ncc = "SELECT 实发数量,实发主数量 FROM VIEW_NCC_XSCK_CS WHERE 销售合同号 = :param;"
                        param = {'param': str(item[0])}
                        ncc.execute(sql_ncc, param)
                        order_data = ncc.fetchall()
                        for key in order_data:
                            # 去掉数据后边自动加的多余0
                            sfsl = (
                                "{:f}".format(key[0]).rstrip('0').rstrip('.')
                                if key[0] is not None
                                else ''
                            )
                            sfzsl = (
                                "{:f}".format(key[1]).rstrip('0').rstrip('.')
                                if key[1] is not None
                                else ''
                            )
                # 组装合同信息
                data.append({
                    'xshth': item[0],
                    # 'xshtgjxmmc': item_hth[1],
                    'xshtmc': item[1],
                    'khmc': item[2],
                    'ywy': item[3],
                    'qyrq': item[4],
                    'ywjz': item[5],
                    'rmbhtjehs': item[6],
                    'rmbhtjebhs': item[7],
                    'bbhtjehs': item[8],
                    'bbhtjebhs': item[9],
                    'djjz': item[10],
                    'hjzsl': item[11],
                    'hjfsl': item[12],
                    'sfsl': sfsl,
                    'sfzsl': sfzsl,
                    'gg':gg,
                    'xh': xh,
                    'kxmc': kxmc,
                    'fkbl': fkbl,
                    'bbdjhs' : bbdjhs,
                    'bbdjbhs' : bbdjbhs,
                    'rmbdjhs' : rmbdjhs,
                    'rmbdjbhs': rmbdjbhs,
                    'xmmc':xmmc,
                })
                #组装项目信息
                xm = {
                    'xmmc': xmmc,
                    'xmbm': xmbm,
                }

                # 组装合同汇总信息
                sum_dict['hjzsl'] += item[11]
                sum_dict['hjfsl'] += item[12]
                sum_dict['rmbhtjehs'] += item[6]
                sum_dict['rmbhtjebhs'] += item[7]
                sum_dict['bbhtjebhs'] += item[8]
                sum_dict['bbhtjehs'] += item[9]
                sum_dict['sfsl'] += int(key[0])
                sum_dict['sfzsl'] += int(key[1])

            data = {'status': '1', 'flage': '1', 'data': data, 'sum_dict': sum_dict, 'xm':xm}
            return data

    def khbm_name(self,khbm):
        """
        把前端传来的客户编码转换成销售合同里需要的id
        因为在销售合同里存的是客户的id，前端拿到的是客户编码所以需要转换一下
        """
        with connections['sqlserver_oa_ecology9'].cursor() as cursor:
            kh_id = ''
            sql = "SELECT id FROM uf_khxxxz WHERE khbm =  %s"
            cursor.execute(sql, (khbm,))
            cx1 = cursor.fetchall()
            for item in cx1:
                kh_id = item[0]
            return kh_id



class CheckJtkhAddView(viewsets.ModelViewSet):
    """
    集团客户查询和新增视图
    """
    queryset = Ar_ap_gnjtkh.objects.all().order_by('-id')
    serializer_class = CheckAr_ap_gnjtkhSerializers


class oa_gnxs_kh(APIView):
    """
    查询OA国内销售的客户信息
    """

    def get(self, request, pk):
        if not pk:
            pk = 1
        page = pk
        page_size = 10

        data = []
        try:
            with connections['sqlserver_oa_ecology9'].cursor() as cursor:
                sql = "SELECT khbm, khqc FROM uf_khxxxz WHERE szbm =  %s"
                cursor.execute(sql, (45,))
                rows = cursor.fetchall()
                # 计算分页的起始和结束索引
                start_index = (page - 1) * page_size
                end_index = start_index + page_size

                # 对查询结果进行切片
                paginated_rows = rows[start_index:end_index]
                # 遍历结果并打印
                for item in paginated_rows:
                    data.append({
                        'khbm': item[0],
                        'khqc': item[1],
                    })
                    # 计算总记录数和总页数
                    total_count = len(rows)
                    total_pages = (total_count + page_size - 1) // page_size

                    response_data = {
                        'data': data,
                        'total_count': total_count,
                        'total_pages': total_pages,
                        'current_page': page,
                        'page_size': page_size
                    }
            return JsonResponse(response_data)
        except Exception as e:
            print(e)
            return JsonResponse({'error': str(e)}, status=500)


class jtkh_oakh_bind(APIView):
    """
    集团客户绑定OA客户
    """

    def post(self, request):
        try:
            data_bind = request.data
            jtkh = data_bind['jtkh']
            oakh = data_bind['oakh']

            Ar_ap_jtkh_oakh.objects.create(oakhname=oakh['name'], oakhcode=oakh['code'], jtkhcode=jtkh['khcode'])
            data = {'ret': True, 'msg': '绑定成功'}
            return JsonResponse(data, safe=False)
        except Exception as e:
            print(e)
            return JsonResponse({'error': str(e)}, status=500)
