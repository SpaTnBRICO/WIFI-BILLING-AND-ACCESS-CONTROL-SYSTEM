from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('voucher/', views.voucher, name='voucher'),
    path('sales_revenue/', views.sales_revenue, name='sales_revenue'),
]