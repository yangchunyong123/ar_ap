# Generated manually on 2025-12-22

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('finance_app', '0023_add_batch_fields_to_prepaymentwriteoff'),
    ]

    operations = [
        migrations.AlterField(
            model_name='supplementarypayment',
            name='payment_date',
            field=models.DateField(blank=True, null=True, verbose_name='实际补交日期'),
        ),
        # 将未确认补交的记录的实际补交日期设置为空
        migrations.RunPython(
            lambda apps, schema_editor: apps.get_model('finance_app', 'SupplementaryPayment').objects.filter(
                status='pending'
            ).update(payment_date=None),
            reverse_code=migrations.RunPython.noop
        ),
    ]

