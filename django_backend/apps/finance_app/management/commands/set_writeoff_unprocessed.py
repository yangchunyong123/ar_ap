from django.core.management.base import BaseCommand
from finance_app.models import ContractAmendment
from django.utils import timezone


class Command(BaseCommand):
    help = 'Set writeoff_processed=False for a given amendment_no'

    def add_arguments(self, parser):
        parser.add_argument('amendment_no', type=str, help='Amendment number, e.g. AMD1765934294898')

    def handle(self, *args, **options):
        amendment_no = options['amendment_no']
        try:
            a = ContractAmendment.objects.get(amendment_no=amendment_no)
            a.writeoff_processed = False
            a.writeoff_date = None
            a.writeoff_notes = (a.writeoff_notes or '') + '\\n[management command] mark unprocessed'
            a.save()
            self.stdout.write(self.style.SUCCESS(f'UPDATED {a.id} {a.writeoff_processed} {a.writeoff_date}'))
        except ContractAmendment.DoesNotExist:
            self.stderr.write(self.style.ERROR(f'Amendment {amendment_no} not found'))












