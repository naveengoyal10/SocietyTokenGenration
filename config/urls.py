"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect
from django.conf import settings
from django.conf.urls.static import static
from django.http import JsonResponse
from django.db import connection
from django.template.loader import render_to_string
from tickets.views import public_ticket

def root(request):
    return redirect('dashboard' if request.user.is_authenticated else 'login')

def health(request):
    result = {'django': 'ok', 'database': 'not_configured', 'login_template': 'not_tested'}
    try:
        connection.ensure_connection()
        result['database'] = 'ok'
    except Exception:
        result['database'] = 'error'
    try:
        render_to_string('accounts/login.html', {'form': None})
        result['login_template'] = 'ok'
    except Exception as exc:
        result['login_template'] = 'error'
        result['template_error'] = str(exc).split('\n', 1)[0]
    return JsonResponse(result)


urlpatterns = [
    path('', root, name='root'),
    path('api/index.py', root, name='api_alias'),
    path('django-admin/', admin.site.urls),
    path('', include('accounts.urls')),
    path('ticket/<uuid:public_id>/', public_ticket, name='public_ticket'),
    path('families/', include('families.urls')),
    path('payments/', include('payments.urls')),
    path('tickets/', include('tickets.urls')),
    path('checkin/', include('checkin.urls')),
    path('reports/', include('reports.urls')),
    path('health/', health, name='health'),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
