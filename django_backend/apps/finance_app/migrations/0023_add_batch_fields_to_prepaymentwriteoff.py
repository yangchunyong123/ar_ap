# Generated manually on 2025-12-05

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('finance_app', '0022_add_amended_contract_no_to_contractamendment'),
    ]

    operations = [
        migrations.AddField(
            model_name='prepaymentwriteoff',
            name='batch_no',
            field=models.CharField(blank=True, max_length=50, null=True, verbose_name='关联发货批次号'),
        ),
        migrations.AddField(
            model_name='prepaymentwriteoff',
            name='delivery',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='finance_app.salesdelivery', verbose_name='关联发货记录'),
        ),
    ]


































