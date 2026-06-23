from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/',     admin.site.urls),
    path('',           include('books.urls')),
    path('comptes/',   include('accounts.urls')),
    path('emprunts/',  include('rentals.urls')),
    path('api/',       include('books.api_urls')),
    path('api/',       include('accounts.api_urls')),
    path('api/',       include('rentals.api_urls')),
    path('api/token/', include('accounts.token_urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
