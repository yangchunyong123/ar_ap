from django.db import models
from apps.common.models import BaseModel


class Ar_ap_xm(BaseModel):
    """
    项目表
    """
    xmname = models.CharField(max_length=100)
    xmnumber = models.CharField(max_length=100)
    xmstatus = models.CharField(max_length=50)
    ssbm = models.CharField(max_length=50)
    xmtype = models.CharField(max_length=100)
    sjxm = models.CharField(max_length=100)
    sjxmname = models.CharField(max_length=100)
    sjxmnumber = models.CharField(max_length=100)
    xmgk = models.CharField(max_length=100)
    status = models.CharField(max_length=1, default=1)
    cjr = models.CharField(max_length=50)

    class Meta:
        db_table = 'ar_ap_xm'


class Ar_ap_yfht(BaseModel):
    """
    项目应付合同表
    """
    htname = models.CharField(max_length=100)
    htnumber = models.CharField(max_length=100)
    htdate = models.CharField(max_length=50)
    gys = models.CharField(max_length=100)
    gysnumber = models.CharField(max_length=100)
    jbr = models.CharField(max_length=100)
    bm = models.CharField(max_length=100)
    htje = models.CharField(max_length=100)
    fkje = models.CharField(max_length=100)
    status = models.CharField(max_length=1, default=1)
    xm_id = models.IntegerField()
    zxm_id = models.IntegerField()
    ncchtbtzj = models.CharField(max_length=100)

    class Meta:
        db_table = 'ar_ap_yfht'


class Ar_ap_ysht(BaseModel):
    """
    项目应收合同表
    """
    htname = models.CharField(max_length=100)
    htbumber = models.CharField(max_length=100)
    khname = models.CharField(max_length=50)
    khnumber = models.CharField(max_length=100)
    gjr = models.CharField(max_length=100)
    bm = models.CharField(max_length=100)
    htje = models.CharField(max_length=100)
    hkje = models.CharField(max_length=100)
    status = models.CharField(max_length=1, default=1)
    xm_id = models.IntegerField()
    zxm_id = models.IntegerField()
    ncc_vbillcode = models.CharField(max_length=100)
    nccdjh = models.CharField(max_length=100)

    class Meta:
        db_table = 'ar_ap_ysht'


class Ar_ap_zxm(BaseModel):
    """
    子项目表
    """
    mxmmc = models.CharField(max_length=100)
    mxmbh = models.CharField(max_length=100)
    status = models.CharField(max_length=1, default=1)
    cjr = models.CharField(max_length=100)
    oa_id = models.IntegerField()
    mxmid = models.IntegerField()
    xm_number = models.CharField(max_length=50)
    modedatacreatedate = models.CharField(max_length=50)
    tbbm = models.CharField(max_length=50)

    class Meta:
        db_table = 'ar_ap_zxm'


class Ar_ap_gnjtkh(BaseModel):
    """
    国内集团客户表
    """
    khname = models.CharField(max_length=255)
    khcode = models.CharField(max_length=50)
    status = models.CharField(max_length=1, default=1)

    class Meta:
        db_table = 'ar_ap_gnjtkh'


class Ar_ap_jtkh_oakh(BaseModel):
    """
    集团客户绑定OA客户表
    """
    oakhname = models.CharField(max_length=255)
    oakhcode = models.CharField(max_length=50)
    jtkhcode = models.CharField(max_length=50)
    status = models.CharField(max_length=1, default=1)

    class Meta:
        db_table = 'ar_ap_jtkh_oakh'