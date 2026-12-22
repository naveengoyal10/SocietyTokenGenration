import io
import re
import urllib.parse
import zipfile
import qrcode
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from families.models import Family
from .models import Ticket
from .services import build_ticket_png, generate_ticket


@login_required
def ticket_list(request):
    tickets = Ticket.objects.select_related('family').all()
    return render(request, 'tickets/list.html', {'tickets': tickets})


@login_required
def generate_all(request):
    if request.method == 'POST':
        base_url = request.build_absolute_uri('/')[:-1]
        count = 0
        for family in Family.objects.filter(payment_status='Paid'):
            if generate_ticket(family, base_url):
                count += 1
        messages.success(request, f'{count} ticket(s) generated or already existing.')
    return redirect('ticket_list')


@login_required
def download_ticket(request, pk):
    ticket = get_object_or_404(Ticket.objects.select_related('family'), pk=pk)
    base_url = request.build_absolute_uri('/')[:-1]
    png = build_ticket_png(ticket, base_url)
    return FileResponse(io.BytesIO(png), as_attachment=True, filename=f'{ticket.token_number}.png')


@login_required
def download_all(request):
    buffer = io.BytesIO()
    base_url = request.build_absolute_uri('/')[:-1]
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as zf:
        for ticket in Ticket.objects.select_related('family').all():
            png = build_ticket_png(ticket, base_url)
            zf.writestr(f'{ticket.token_number}-{ticket.family.flat_number}.png', png)
    buffer.seek(0)
    return FileResponse(buffer, as_attachment=True, filename='christmas-party-tickets.zip')


def public_ticket_qr(request, public_id):
    ticket = get_object_or_404(Ticket, secure_public_id=public_id)
    public_url = request.build_absolute_uri(f'/ticket/{ticket.secure_public_id}/')
    qr = qrcode.make(public_url)
    buffer = io.BytesIO()
    qr.save(buffer, format='PNG')
    return HttpResponse(buffer.getvalue(), content_type='image/png')


def public_ticket(request, public_id):
    ticket = get_object_or_404(Ticket.objects.select_related('family'), secure_public_id=public_id)
    checked_in = ticket.checkins.exists()
    valid = ticket.family.payment_status == 'Paid' and not checked_in
    return render(request, 'tickets/public.html', {'ticket': ticket, 'checked_in': checked_in, 'valid': valid})


@login_required
def send_ticket_whatsapp(request, pk):
    ticket = get_object_or_404(Ticket.objects.select_related('family'), pk=pk)
    family = ticket.family

    digits = re.sub(r'\D', '', str(family.contact_number or ''))
    if digits.startswith('00'):
        digits = digits[2:] 
    if digits.startswith('0') and len(digits) == 11:
        digits = '91' + digits[1:] 
    elif len(digits) == 10:
        digits = '91' + digits

    if len(digits) < 10:
        messages.error(request, f'WhatsApp could not be opened: {family.family_name} has no valid contact number.')
        return redirect('ticket_list')

    public_path = f'/ticket/{ticket.secure_public_id}/'
    public_url = request.build_absolute_uri(public_path)
    message = (
        '🎄 CHRISTMAS PARTY 2026\n'
        'Aros R13 – Life Republic, Pune\n\n'
        f'Token: {ticket.token_number}\n'
        f'Flat: {family.flat_number}\n'
        f'Family: {family.family_name}\n'
        f'Members: {family.number_of_members}\n'
        f'Payment: {family.payment_status.upper()}\n'
        'Entry: VALID ENTRY\n\n'
        f'View/scan ticket: {public_url}\n'
        'Please present this QR ticket at the entry.'
    )

    wa_url = 'https://api.whatsapp.com/send?phone=' + urllib.parse.quote(digits)
    wa_url += '&text=' + urllib.parse.quote(message)
    return redirect(wa_url)


def qr_ticket(request, public_id):
    ticket = get_object_or_404(Ticket.objects.select_related('family'), secure_public_id=public_id)
    public_path = f'/ticket/{ticket.secure_public_id}/'
    public_url = request.build_absolute_uri(public_path)
    qr = qrcode.make(public_url)
    buffer = io.BytesIO()
    qr.save(buffer, format='PNG')
    buffer.seek(0)
    return FileResponse(buffer, content_type='image/png')
