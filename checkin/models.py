from django.contrib.auth.models import User
from django.db import models
from tickets.models import Ticket

# Create your models here.

class CheckIn(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='checkins')
    checked_in_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name='checkins')
    checked_in_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-checked_in_at']
        indexes = [models.Index(fields=['ticket', 'checked_in_at'])]
        constraints = [models.UniqueConstraint(fields=['ticket'], name='unique_ticket_checkin')]

    def __str__(self):
        return f'{self.ticket.token_number} at {self.checked_in_at}'
