# Generated manually for adding writeoff fields to ContractAmendment

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('finance_app', '0012_contractamendment'),
    ]

    operations = [
        migrations.AddField(
            model_name='contractamendment',
            name='writeoff_processed',
            field=models.BooleanField(default=False, verbose_name='是否已处理核销'),
        ),
        migrations.AddField(
            model_name='contractamendment',
            name='writeoff_date',
            field=models.DateField(blank=True, null=True, verbose_name='核销处理日期'),
        ),
        migrations.AddField(
            model_name='contractamendment',
            name='writeoff_notes',
            field=models.TextField(blank=True, null=True, verbose_name='核销处理备注'),
        ),
    ]