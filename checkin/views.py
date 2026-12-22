import json, uuid
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from tickets.models import Ticket
from families.models import Family
from payments.models import Payment
from .models import CheckIn


def extract_uuid(value):
    value = str(value).strip().rstrip('/')
    if '/' in value:
        value = value.rsplit('/', 1)[-1]
    return uuid.UUID(value)


@login_required
def scanner(request):
    return render(request, 'checkin/scanner.html')


@login_required
@require_POST
def lookup_ticket(request):
    try:
        public_id = extract_uuid(json.loads(request.body).get('qr') or '')
        ticket = Ticket.objects.select_related('family').get(secure_public_id=public_id)
    except (Ticket.DoesNotExist, ValueError, TypeError, json.JSONDecodeError, KeyError):
        return JsonResponse({'ok': False, 'message': 'INVALID TICKET'}, status=404)
    checkin = ticket.checkins.select_related('checked_in_by').first()
    unpaid = ticket.family.payment_status != 'Paid'
    return JsonResponse({'ok': True, 'token': ticket.token_number, 'flat': ticket.family.flat_number,
        'family': ticket.family.family_name, 'members': ticket.family.number_of_members,
        'payment': ticket.family.payment_status, 'checked_in': bool(checkin),
        'entry': 'ALREADY CHECKED IN' if checkin else ('INVALID - UNPAID' if unpaid else 'VALID ENTRY')})


@login_required
@require_POST
def checkin_ticket(request):
    try:
        public_id = extract_uuid(json.loads(request.body).get('qr') or '')
        with transaction.atomic():
            ticket = Ticket.objects.select_for_update().select_related('family').get(secure_public_id=public_id)
            if ticket.family.payment_status != 'Paid':
                return JsonResponse({'ok': False, 'message': 'ENTRY NOT ALLOWED - UNPAID FAMILY'})
            if ticket.checkins.exists():
                return JsonResponse({'ok': False, 'message': 'ALREADY CHECKED IN'})
            CheckIn.objects.create(ticket=ticket, checked_in_by=request.user)
        return JsonResponse({'ok': True, 'message': 'CHECK IN SUCCESSFUL', 'token': ticket.token_number,
            'family': ticket.family.family_name, 'flat': ticket.family.flat_number, 'members': ticket.family.number_of_members})
    except (Ticket.DoesNotExist, ValueError, TypeError, json.JSONDecodeError, KeyError):
        return JsonResponse({'ok': False, 'message': 'INVALID TICKET'}, status=404)


@login_required
def delete_all_data(request):
    if not request.user.is_superuser:
        raise PermissionDenied

    counts = {
        'checkins': CheckIn.objects.count(),
        'tickets': Ticket.objects.count(),
        'payments': Payment.objects.count(),
        'families': Family.objects.count(),
    }
    if request.method == 'POST':
        if request.POST.get('confirmation', '').strip().upper() != 'DELETE':
            messages.error(request, 'Type DELETE to confirm complete data deletion.')
            return redirect('delete_all_data')
        with transaction.atomic():
            Payment.objects.all().delete()
            CheckIn.objects.all().delete()
            Ticket.objects.all().delete()
            Family.objects.all().delete()
        messages.success(request, 'All party data has been deleted. Admin accounts were preserved.')
        return redirect('dashboard')
    return render(request, 'checkin/delete_all_data.html', {'counts': counts})


@login_required
def clear_entries(request):
    if not request.user.is_superuser:
        raise PermissionDenied
    if request.method == 'POST':
        with transaction.atomic():
            count = CheckIn.objects.count()
            CheckIn.objects.all().delete()
        messages.success(request, f'Deleted {count} check-in entry(ies).')
        return redirect('dashboard')
    count = CheckIn.objects.count()
    return render(request, 'checkin/clear_entries.html', {'entry_count': count})
