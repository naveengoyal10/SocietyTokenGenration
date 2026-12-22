from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from families.models import Family
from .models import Payment
from tickets.services import generate_ticket


@login_required
def payment_list(request):
    families = Family.objects.all().order_by('flat_number')
    return render(request, 'payments/list.html', {'families': families})


@login_required
def approve_payment(request, pk):
    if request.method != 'POST':
        return redirect('payment_list')
    family = get_object_or_404(Family, pk=pk)
    status = request.POST.get('status', 'Pending')
    if status not in ('Paid', 'Pending'):
        messages.error(request, 'Invalid payment status.')
        return redirect('payment_list')
    with transaction.atomic():
        family.payment_status = status
        family.save(update_fields=['payment_status', 'updated_at'])
        Payment.objects.create(family=family, status=status, amount=family.amount, updated_by=request.user)
        if status == 'Paid':
            base_url = request.build_absolute_uri('/')[:-1]
            generate_ticket(family, base_url)
    messages.success(request, f'Payment status updated to {status}.')
    return redirect('payment_list')
