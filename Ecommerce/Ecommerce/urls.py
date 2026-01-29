from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from recommendations.views import product_list  # Set as homepage view
from recommendations.models import Order


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', product_list, name='home'),  # Homepage
    path('recommendations/', include('recommendations.urls')),  # App routes
    path('accounts/', include('django.contrib.auth.urls')),  # Login/Logout views
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
