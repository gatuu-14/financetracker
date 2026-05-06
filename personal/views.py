from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib import messages
from django.db.models import Sum
from datetime import datetime, timedelta
from .models import Transaction

def index(request):
    return render(request, 'personal/index.html')

def add_transaction(request):
    if request.method == 'POST':
        transaction = Transaction(
            type=request.POST['type'],
            category=request.POST['category'],
            amount=float(request.POST['amount']),
            description=request.POST.get('description', '')
        )
        transaction.save()
        messages.success(request, 'Transaction added successfully!')
        return redirect('/')
    return render(request, 'personal/add_transaction.html')

def delete_transaction(request, id):
    transaction = get_object_or_404(Transaction, id=id)
    transaction.delete()
    messages.success(request, 'Transaction deleted successfully!')
    return redirect('/')

def api_summary(request):
    transactions = Transaction.objects.all()
    
    # Calculate totals
    total_income = sum(float(t.amount) for t in transactions if t.type == 'income')
    total_expenses = sum(float(t.amount) for t in transactions if t.type == 'expense')
    balance = total_income - total_expenses
    
    # Current month
    now = datetime.now()
    start_of_month = datetime(now.year, now.month, 1)
    monthly_transactions = Transaction.objects.filter(date__gte=start_of_month)
    monthly_income = sum(float(t.amount) for t in monthly_transactions if t.type == 'income')
    monthly_expenses = sum(float(t.amount) for t in monthly_transactions if t.type == 'expense')
    monthly_balance = monthly_income - monthly_expenses
    
    # Category breakdown
    categories = []
    expense_categories = Transaction.objects.filter(type='expense').values('category').annotate(total=Sum('amount'))
    for cat in expense_categories:
        categories.append({
            'category': cat['category'],
            'amount': float(cat['total'])
        })
    
    # Recent transactions
    recent = Transaction.objects.order_by('-date')[:10]
    recent_data = [{
        'id': t.id,
        'type': t.type,
        'category': t.category,
        'amount': float(t.amount),
        'description': t.description,
        'date': t.date.strftime('%Y-%m-%d')
    } for t in recent]
    
    # Budget alerts (monthly budget of $1000)
    budget_alerts = []
    if monthly_expenses > 1000:
        budget_alerts.append(f"⚠️ You've spent ${monthly_expenses:.2f} this month (over $1000 budget)")
    elif monthly_expenses > 800:
        budget_alerts.append(f"⚠️ Close to budget: ${monthly_expenses:.2f} spent this month")
    
    # Monthly data for chart (last 6 months)
    monthly_data = []
    for i in range(5, -1, -1):
        month_date = now - timedelta(days=30*i)
        month_start = datetime(month_date.year, month_date.month, 1)
        
        month_income = Transaction.objects.filter(
            type='income', 
            date__year=month_start.year, 
            date__month=month_start.month
        ).aggregate(Sum('amount'))['amount__sum'] or 0
        
        month_expense = Transaction.objects.filter(
            type='expense', 
            date__year=month_start.year, 
            date__month=month_start.month
        ).aggregate(Sum('amount'))['amount__sum'] or 0
        
        monthly_data.append({
            'month': month_start.strftime('%b %Y'),
            'income': float(month_income),
            'expenses': float(month_expense)
        })
    
    return JsonResponse({
        'total_income': float(total_income),
        'total_expenses': float(total_expenses),
        'balance': float(balance),
        'monthly_income': float(monthly_income),
        'monthly_expenses': float(monthly_expenses),
        'monthly_balance': float(monthly_balance),
        'categories': categories,
        'recent_transactions': recent_data,
        'budget_alerts': budget_alerts,
        'monthly_data': monthly_data
    })