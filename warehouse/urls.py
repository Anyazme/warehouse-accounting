from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from inventory import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('django.contrib.auth.urls')),  # ← ЛОГИН Django!
    path('', views.dashboard, name='dashboard'),
]
