import io
import qrcode
from django.core.files.base import ContentFile
from django.db import transaction
from django.db.models import Max
from PIL import Image, ImageDraw, ImageFont
from .models import Ticket


def next_token():
    last = Ticket.objects.aggregate(v=Max('id'))['v'] or 0
    return f'XMAS-{last + 1:03d}'


@transaction.atomic
def generate_ticket(family, base_url=''):
    if family.payment_status != 'Paid':
        return None
    existing = getattr(family, 'ticket', None)
    if existing:
        return existing
    ticket = Ticket.objects.create(family=family, token_number=next_token())
    url = f'{base_url}/ticket/{ticket.secure_public_id}/' if base_url else f'/ticket/{ticket.secure_public_id}/'
    qr = qrcode.make(url)
    qr_bytes = io.BytesIO(); qr.save(qr_bytes, format='PNG')
    ticket.qr_code.save(f'{ticket.token_number}-qr.png', ContentFile(qr_bytes.getvalue()), save=False)

    canvas = Image.new('RGB', (900, 600), '#12372A')
    draw = ImageDraw.Draw(canvas)
    gold = '#D4AF37'; white = '#FFFFFF'; red = '#C41E3A'
    draw.rectangle((30, 30, 870, 570), outline=gold, width=5)
    try:
        title_font = ImageFont.truetype('arial.ttf', 48)
        font = ImageFont.truetype('arial.ttf', 30)
        small = ImageFont.truetype('arial.ttf', 24)
    except Exception:
        title_font = font = small = ImageFont.load_default()
    draw.text((450, 70), 'CHRISTMAS PARTY 2026', fill=gold, anchor='ma', font=title_font)
    draw.text((450, 125), 'Aros R13 - Life Republic, Pune', fill=white, anchor='ma', font=small)
    draw.text((60, 220), f'Token: {ticket.token_number}', fill=white, font=font)
    draw.text((60, 270), f'Flat: {family.flat_number}', fill=white, font=font)
    draw.text((60, 320), f'Family: {family.family_name}', fill=white, font=font)
    draw.text((60, 370), f'Members: {family.number_of_members}', fill=white, font=font)
    draw.text((60, 420), f'Payment: {family.payment_status.upper()}', fill=gold, font=font)
    qr_resized = qr.convert('RGB').resize((220, 220))
    canvas.paste(qr_resized, (620, 300))
    draw.text((730, 535), 'SCAN TO ENTER', fill=white, anchor='ma', font=small)
    png = io.BytesIO(); canvas.save(png, format='PNG')
    ticket.ticket_image.save(f'{ticket.token_number}.png', ContentFile(png.getvalue()), save=True)
    return ticket
