from django.shortcuts import render

# Create your views here.
def index(request):
	return render(request, 'dashboard/index.html', {})

def voucher(request):
	return render(request, 'dashboard/voucher.html', {})

def sales_revenue(request):
	return render(request, 'dashboard/sales_revenue.html', {})