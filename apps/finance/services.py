"""Financial calculations, kept apart from views so pages and APIs can share them."""
from decimal import Decimal

from django.db.models import Q, Sum

from .models import Transaction


def income_and_expense(transactions):
    totals = transactions.aggregate(
        income=Sum("amount", filter=Q(transaction_type=Transaction.Type.INCOME)),
        expense=Sum("amount", filter=Q(transaction_type=Transaction.Type.EXPENSE)),
    )
    # Sum returns None when there are no rows.
    zero = Decimal("0.00")
    return totals["income"] or zero, totals["expense"] or zero


def current_balance():
    """All-time income minus all-time expenses, so it carries over between months."""
    income, expense = income_and_expense(Transaction.objects.all())
    return income - expense


def in_month(transactions, year, month):
    return transactions.filter(date__year=year, date__month=month)
