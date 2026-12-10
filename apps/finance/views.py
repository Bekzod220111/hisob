from datetime import datetime

from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseBadRequest
from django.shortcuts import render
from openpyxl import Workbook
from openpyxl.styles import Font

from . import services
from .models import Transaction


@login_required
def dashboard(request):
    return render(request, "finance/dashboard.html")


@login_required
def export_xlsx(request):
    """Real Excel file. ?month=YYYY-MM for one month, otherwise everything."""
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

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "HISOB"
    sheet.append(["Sana", "Turi", "Summa (UZS)", "Izoh"])
    for cell in sheet[1]:
        cell.font = Font(bold=True)

    for item in transactions:
        sheet.append(
            [
                item.date,
                "Kirim" if item.transaction_type == Transaction.Type.INCOME else "Chiqim",
                item.amount,
                item.description,
            ]
        )
        row = sheet.max_row
        sheet.cell(row, 1).number_format = "DD.MM.YYYY"
        sheet.cell(row, 3).number_format = "#,##0.00"
        # Force text: a description like "=1+1" must never run as a formula.
        sheet.cell(row, 4).data_type = "s"

    for column, width in zip("ABCD", (13, 10, 18, 45)):
        sheet.column_dimensions[column].width = width
    sheet.freeze_panes = "A2"

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = f'attachment; filename="{name}.xlsx"'
    workbook.save(response)
    return response
