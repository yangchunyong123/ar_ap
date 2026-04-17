from finance_app.models import ContractAmendment
from django.utils import timezone

AMENDMENT_NO = 'AMD1765934294898'

def run():
    a = ContractAmendment.objects.get(amendment_no=AMENDMENT_NO)
    a.writeoff_processed = False
    a.writeoff_date = None
    a.writeoff_notes = (a.writeoff_notes or '') + '\n[script] mark unprocessed'
    a.save()
    print('UPDATED', a.id, a.writeoff_processed, a.writeoff_date)

if __name__ == '__main__':
    run()












