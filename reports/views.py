from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.http import HttpResponse
from django.shortcuts import render
from openpyxl import Workbook
from families.models import Family
from tickets.models import Ticket


@login_required
def dashboard(request):
    paid = Family.objects.filter(payment_status='Paid')
    pending = Family.objects.filter(payment_status='Pending')
    checked_in_ids = Ticket.objects.filter(checkins__isnull=False).values_list('family_id', flat=True)
    checked_members = Family.objects.filter(id__in=checked_in_ids).aggregate(v=Sum('number_of_members'))['v'] or 0
    total_members = Family.objects.aggregate(v=Sum('number_of_members'))['v'] or 0
    context = {
        'total_families': Family.objects.count(), 'total_persons': total_members,
        'paid_families': paid.count(), 'pending_families': pending.count(),
        'ticket_count': Ticket.objects.count(), 'checked_families': len(set(checked_in_ids)),
        'checked_persons': checked_members,
        'remaining_persons': max(total_members - checked_members, 0),
    }
    return render(request, 'reports/dashboard.html', context)


@login_required
def export_report(request, report):
    filters = {'all': Family.objects.all(), 'paid': Family.objects.filter(payment_status='Paid'),
               'pending': Family.objects.filter(payment_status='Pending')}.get(report)
    if report == 'tickets': filters = None
    wb = Workbook(); ws = wb.active
    if report == 'tickets':
        ws.append(['Token', 'Flat', 'Family', 'Members', 'Payment', 'Checked In'])
        for t in Ticket.objects.select_related('family'):
            ws.append([t.token_number, t.family.flat_number, t.family.family_name, t.family.number_of_members,
                       t.family.payment_status, 'Yes' if t.checkins.exists() else 'No'])
    else:
        ws.append(['Flat Number', 'Family Name', 'Contact Number', 'Members', 'Amount', 'Payment Status'])
        for f in (filters or []):
            ws.append([f.flat_number, f.family_name, f.contact_number, f.number_of_members, float(f.amount), f.payment_status])
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="{report}-report.xlsx"'
    wb.save(response)
    return response
