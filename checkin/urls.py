from django.urls import path
from . import views

urlpatterns = [
    path('scanner/', views.scanner, name='scanner'),
    path('entries/clear/', views.clear_entries, name='clear_entries'),
    path('data/delete-all/', views.delete_all_data, name='delete_all_data'),
    path('api/lookup/', views.lookup_ticket, name='lookup_ticket'),
    path('api/checkin/', views.checkin_ticket, name='checkin_ticket'),
]
