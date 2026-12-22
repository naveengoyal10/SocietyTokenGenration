from django.urls import path
from . import views
urlpatterns = [path('', views.payment_list, name='payment_list'), path('<int:pk>/approve/', views.approve_payment, name='approve_payment')]
