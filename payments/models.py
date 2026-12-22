from django.contrib.auth.models import User
from django.db import models
from families.models import Family


class Payment(models.Model):
    family = models.ForeignKey(Family, on_delete=models.CASCADE, related_name='payment_history')
    status = models.CharField(max_length=10)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    updated_by = models.ForeignKey(User, on_delete=models.PROTECT)
    updated_at = models.DateTimeField(auto_now=True)
