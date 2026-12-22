from django.db import models


class Family(models.Model):
    class PaymentStatus(models.TextChoices):
        PAID = 'Paid', 'Paid'
        PENDING = 'Pending', 'Pending'

    flat_number = models.CharField(max_length=30, unique=True, db_index=True)
    family_name = models.CharField(max_length=120)
    contact_number = models.CharField(max_length=15)
    number_of_members = models.PositiveIntegerField()
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    payment_status = models.CharField(max_length=10, choices=PaymentStatus.choices, default=PaymentStatus.PENDING, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['flat_number']

    def __str__(self):
        return f'{self.flat_number} - {self.family_name}'
