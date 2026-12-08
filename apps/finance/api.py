from datetime import datetime

from django.utils import timezone
from rest_framework import viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services
from .models import Transaction
from .serializers import TransactionSerializer


def parse_month(value):
    """Turn "YYYY-MM" into (year, month)."""
    try:
        parsed = datetime.strptime(value, "%Y-%m")
    except ValueError:
        raise ValidationError({"month": "Use the format YYYY-MM, for example 2026-12."})
    return parsed.year, parsed.month


class TransactionViewSet(viewsets.ModelViewSet):
    """List, create, edit and delete. Filters: ?month=YYYY-MM and ?type=INCOME."""

    serializer_class = TransactionSerializer

    def get_queryset(self):
        queryset = Transaction.objects.all()
        # Filters apply to the list only, not to a single transaction.
        if self.action != "list":
            return queryset

        month = self.request.query_params.get("month")
        if month:
            queryset = services.in_month(queryset, *parse_month(month))

        kind = self.request.query_params.get("type")
        if kind:
            if kind not in Transaction.Type.values:
                raise ValidationError({"type": "Use INCOME or EXPENSE."})
            queryset = queryset.filter(transaction_type=kind)
        return queryset


class SummaryView(APIView):
    """Totals of the selected month plus the current all-time balance."""

    def get(self, request):
        value = request.query_params.get("month") or f"{timezone.localdate():%Y-%m}"
        year, month = parse_month(value)
        income, expense = services.income_and_expense(
            services.in_month(Transaction.objects.all(), year, month)
        )
        # Strings, like DRF's DecimalField, so JavaScript does not round money.
        return Response(
            {
                "month": f"{year}-{month:02d}",
                "month_income": f"{income:.2f}",
                "month_expense": f"{expense:.2f}",
                "current_balance": f"{services.current_balance():.2f}",
            }
        )
