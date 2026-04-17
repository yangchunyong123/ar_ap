from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('finance_app', '0025_alter_prepaymentwriteoff_payment_type_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='writeoffitem',
            name='remaining_material',
            field=models.DecimalField(blank=True, decimal_places=2, max_digits=12, null=True, verbose_name='剩余备料款'),
        ),
        migrations.AddField(
            model_name='writeoffitem',
            name='remaining_prepayment',
            field=models.DecimalField(blank=True, decimal_places=2, max_digits=12, null=True, verbose_name='剩余预付款'),
        ),
    ]
