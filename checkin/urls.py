from django.urls import path
from . import views
urlpatterns = [path('scanner/', views.scanner, name='scanner'), path('api/lookup/', views.lookup_ticket, name='lookup_ticket'), path('api/checkin/', views.checkin_ticket, name='checkin_ticket')]
