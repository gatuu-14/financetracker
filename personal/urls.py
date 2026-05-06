from django.urls import path
from . import views

app_name = 'personal'

urlpatterns = [
    path('', views.index, name='index'),
    path('add/', views.add_transaction, name='add'),
    path('delete/<int:id>/', views.delete_transaction, name='delete'),
    path('api/summary/', views.api_summary, name='api_summary'),
]