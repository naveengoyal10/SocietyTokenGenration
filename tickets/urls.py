from django.urls import path
from . import views

urlpatterns = [
    path('', views.ticket_list, name='ticket_list'),
    path('generate/', views.generate_all, name='generate_all'),
    path('download/all/', views.download_all, name='download_all'),
    path('<int:pk>/download/', views.download_ticket, name='download_ticket'),
    path('<int:pk>/whatsapp/', views.send_ticket_whatsapp, name='send_ticket_whatsapp'),
    path('secure/<uuid:public_id>/', views.public_ticket, name='public_ticket_legacy'),
    path('<uuid:public_id>/qr.png', views.public_ticket_qr, name='public_ticket_qr'),
]
