from django.contrib.auth.models import User
from django.db import models


class Claim(models.Model):
    employee = models.ForeignKey(User, on_delete=models.PROTECT)
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    receipt = models.TextField()
    status = models.CharField(max_length=16, default="submitted")
    advice = models.TextField(blank=True)

    def __str__(self):
        return f"{self.employee} — ${self.amount}"


class Decision(models.Model):
    claim = models.ForeignKey(Claim, on_delete=models.CASCADE)
    reviewer = models.ForeignKey(User, on_delete=models.PROTECT)
    outcome = models.CharField(max_length=16)
    created = models.DateTimeField(auto_now_add=True)
