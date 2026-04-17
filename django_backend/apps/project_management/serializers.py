from rest_framework import serializers
from .models import *


class CheckAr_ap_xmSerializers(serializers.ModelSerializer):
    """
    查询所有项目
    """
    class Meta:
        model = Ar_ap_xm
        fields = '__all__'


class CheckAr_ap_zxmSerializers(serializers.ModelSerializer):
    """
    查询子项目
    """
    class Meta:
        model = Ar_ap_zxm
        fields = '__all__'

class CheckAr_ap_yshtSerializers(serializers.ModelSerializer):
    """
    查询项目下的应收合同
    """
    class Meta:
        model = Ar_ap_ysht
        fields = '__all__'

class CheckAr_ap_yfhtSerializers(serializers.ModelSerializer):
    """
    查询项目下的应付合同
    """
    class Meta:
        model = Ar_ap_yfht
        fields = '__all__'


class CheckAr_ap_gnjtkhSerializers(serializers.ModelSerializer):
    """
    查询国内集团客户
    """
    class Meta:
        model = Ar_ap_gnjtkh
        fields = '__all__'