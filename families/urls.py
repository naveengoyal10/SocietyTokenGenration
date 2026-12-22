from django.urls import path
from . import views

urlpatterns = [
    path('', views.family_list, name='family_list'),
    path('add/', views.family_create, name='family_create'),
    path('<int:pk>/edit/', views.family_edit, name='family_edit'),
    path('<int:pk>/delete/', views.family_delete, name='family_delete'),
    path('upload/', views.excel_upload, name='excel_upload'),
]
