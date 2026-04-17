from apps.project_management import views
from django.conf.urls.static import static
from django.conf import settings
from rest_framework import routers
from django.urls import path, include

router = routers.DefaultRouter()
router.register('check_JtkhAdd', views.CheckJtkhAddView)

urlpatterns = [
    path('', include(router.urls)),
    path('Addxm/', views.Addxm.as_view(), name='Addxm'),
    path('XmCheck/<int:pk>/', views.XmCheck.as_view(), name='XmCheck'),
    path('serachysht/', views.serachysht.as_view(), name='serachysht'),
    path('serachyfht/', views.serachyfht.as_view(), name='serachyfht'),
    path('xmserach/', views.xmserach.as_view(), name='xmserach'),
    path('sjxmcheck/<int:pk>/', views.sjxmcheck.as_view(), name='sjxmcheck'),
    path('zxm/', views.zxm.as_view(), name='zxm'),
    path('oaxmcheck/<int:pk>/', views.oaxmcheck.as_view(), name='oaxmcheck'),
    path('xm_binding/', views.xm_binding.as_view(), name='xm_binding'),
    path('xmbddata/', views.xmbddata.as_view(), name='xmbddata'),
    path('oaxshtcheck/', views.oaxshtcheck.as_view(), name='oaxshtcheck'),
    path('oacghtcheck/', views.oacghtcheck.as_view(), name='oacghtcheck'),
    path('oakhdata/', views.oakhdata.as_view(), name='oakhdata'),
    path('khcxht/', views.khcxht.as_view(), name='khcxht'),
    path('xsxmsjserach/<int:pk>/', views.xsxmsjserach.as_view(), name='xsxmsjserach'),
    path('xsxmoaserach/<int:pk>/', views.xsxmoaserach.as_view(), name='xsxmoaserach'),
    path('cgxmcgserach/<int:pk>/', views.cgxmcgserach.as_view(), name='cgxmcgserach'),
    path('cgxmoaserach/<int:pk>/', views.cgxmoaserach.as_view(), name='cgxmoaserach'),
    path('oa_gnxs_kh/<int:pk>/', views.oa_gnxs_kh.as_view(), name='oa_gnxs_kh'),
    path('jtkh_oakh_bind/', views.jtkh_oakh_bind.as_view(), name='jtkh_oakh_bind'),
]
# 添加这行 允许所有的media文件被访问
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)