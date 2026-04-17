# Generated manually on 2025-12-05

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('finance_app', '0021_alter_contractsettlement_contract_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='contractamendment',
            name='amended_contract_no',
            field=models.CharField(blank=True, default='', max_length=50, null=True, verbose_name='补充协议合同号'),
        ),
        migrations.AlterField(
            model_name='contractamendment',
            name='contract_no',
            field=models.CharField(default='', max_length=50, verbose_name='原合同编号'),
        ),
    ]


































