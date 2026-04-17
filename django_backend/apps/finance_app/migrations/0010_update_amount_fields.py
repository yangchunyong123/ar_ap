# Generated manually to fix amount field max_digits issue

from django.db import migrations, models


class Migration(migrations.Migration):
    """
    更新WriteOff和WriteOffItem模型的amount字段，将max_digits从12增加到18
    解决"请确保总计不超过 12 个数字"的验证错误
    """

    dependencies = [
        ('finance_app', '0009_alter_contractsettlement_settlement_no'),
    ]

    operations = [
        # 更新WriteOff模型的amount字段
        migrations.AlterField(
            model_name='writeoff',
            name='amount',
            field=models.DecimalField(decimal_places=2, default=0, max_digits=18, verbose_name='核销金额'),
        ),
        # 更新WriteOffItem模型的amount字段
        migrations.AlterField(
            model_name='writeoffitem',
            name='amount',
            field=models.DecimalField(decimal_places=2, max_digits=18, verbose_name='核销金额'),
        ),
    ]