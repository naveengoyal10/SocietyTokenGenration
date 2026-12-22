import uuid
from django.db import models
from families.models import Family

# Create your models here.

class Ticket(models.Model):
    family = models.OneToOneField(Family, on_delete=models.CASCADE, related_name='ticket')
    token_number = models.CharField(max_length=20, unique=True, db_index=True)
    secure_public_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False, db_index=True)
    qr_code = models.ImageField(upload_to='tickets/qr/', blank=True)
    ticket_image = models.ImageField(upload_to='tickets/png/', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.token_number
