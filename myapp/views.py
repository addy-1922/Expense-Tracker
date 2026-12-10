import datetime

from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ExpenseForm
from .models import Expense


def index(request):
    if request.method == "POST":
        expense_form = ExpenseForm(request.POST)
        if expense_form.is_valid():
            expense_form.save()
            return redirect("index")
    else:
        expense_form = ExpenseForm()

    expenses = Expense.objects.all().order_by("-date", "-id")
    total_expenses = expenses.aggregate(total=Sum("amount"))["total"] or 0

    today = datetime.date.today()
    yearly_sum = Expense.objects.filter(
        date__gt=today - datetime.timedelta(days=365)
    ).aggregate(total=Sum("amount"))["total"] or 0
    monthly_sum = Expense.objects.filter(
        date__gt=today - datetime.timedelta(days=30)
    ).aggregate(total=Sum("amount"))["total"] or 0
    weekly_sum = Expense.objects.filter(
        date__gt=today - datetime.timedelta(days=7)
    ).aggregate(total=Sum("amount"))["total"] or 0

    daily_sums = (
        Expense.objects.values("date")
        .order_by("date")
        .annotate(sum=Sum("amount"))
    )
    categorical_sums = Expense.objects.values("category").annotate(
        sum=Sum("amount")
    )

    return render(
        request,
        "myapp/dark-modern-index.html",
        {
            "expense_form": expense_form,
            "expenses": expenses,
            "total_expenses": total_expenses,
            "yearly_sum": yearly_sum,
            "monthly_sum": monthly_sum,
            "weekly_sum": weekly_sum,
            "daily_sums": daily_sums,
            "categorical_sums": categorical_sums,
        },
    )


def edit(request, id):
    expense = get_object_or_404(Expense, id=id)
    if request.method == "POST":
        expense_form = ExpenseForm(request.POST, instance=expense)
        if expense_form.is_valid():
            expense_form.save()
            return redirect("index")
    else:
        expense_form = ExpenseForm(instance=expense)

    return render(
        request,
        "myapp/modern-edit.html",
        {"expense_form": expense_form},
    )


def delete(request, id):
    if request.method == "POST":
        expense = get_object_or_404(Expense, id=id)
        expense.delete()
    return redirect("index")
