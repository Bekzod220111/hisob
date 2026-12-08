from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class Transaction(models.Model):
    """One income or expense of the family.

    There is deliberately no user field: the family shares one account,
    so every transaction belongs to the same single budget.
    """

    class Type(models.TextChoices):
        INCOME = "INCOME", "Income"
        EXPENSE = "EXPENSE", "Expense"

    transaction_type = models.CharField(max_length=7, choices=Type.choices)
    # Decimal, never float: money must not pick up rounding errors.
    amount = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    description = models.CharField(max_length=255, blank=True)
    date = models.DateField(default=timezone.localdate, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(amount__gt=0),
                name="transaction_amount_positive",
            ),
            models.CheckConstraint(
                condition=models.Q(transaction_type__in=["INCOME", "EXPENSE"]),
                name="transaction_type_valid",
            ),
        ]

    def __str__(self):
        return f"{self.date} {self.transaction_type} {self.amount}"
