import csv
from datetime import datetime

from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseBadRequest
from django.shortcuts import render

from . import services
from .models import Transaction


@login_required
def dashboard(request):
    return render(request, "finance/dashboard.html")


def _safe(text):
    """Stop Excel from running a description like "=1+1" as a formula."""
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


@login_required
def export_csv(request):
    """Opens in Excel by double click. ?month=YYYY-MM for one month, otherwise everything."""
    transactions = Transaction.objects.order_by("date", "id")
    month = request.GET.get("month")
    name = "hisob_hammasi"
    if month:
        try:
            parsed = datetime.strptime(month, "%Y-%m")
        except ValueError:
            return HttpResponseBadRequest("Oy noto'g'ri. Misol: 2026-12")
        transactions = services.in_month(transactions, parsed.year, parsed.month)
        name = f"hisob_{parsed.year}-{parsed.month:02d}"

    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="{name}.csv"'
    response.write("﻿")  # BOM: Excel reads Cyrillic correctly
    # ";" and decimal comma: what Excel expects on Russian/Uzbek Windows.
    writer = csv.writer(response, delimiter=";")
    writer.writerow(["Sana", "Turi", "Summa", "Izoh"])
    for item in transactions:
        writer.writerow(
            [
                item.date.strftime("%d.%m.%Y"),
                "Kirim" if item.transaction_type == Transaction.Type.INCOME else "Chiqim",
                f"{item.amount:.2f}".replace(".", ","),
                _safe(item.description),
            ]
        )
    return response
