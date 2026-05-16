from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('comptes/', include('accounts.urls')),
    path('donneurs/', include('donors.urls')),
    path('hopitaux/', include('hospitals.urls')),
    path('campagnes/', include('campaigns.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)