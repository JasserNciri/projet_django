"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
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
from django.views.generic import RedirectView
from django.contrib.auth.views import LoginView as Loginview,LogoutView

from rest_framework.routers import DefaultRouter

from EntrepriseApp.views import inscriptionView, profilView, profilUpdateView, profilDeleteView
from ExpeditionApp.api_views import ExpeditionViewSet
from VehiculeApp.api_views import VehiculeViewSet
from OffreApp.api_views import OffreViewSet
from EntrepriseApp.api_views import EntrepriseViewSet

router = DefaultRouter()
router.register('expeditions', ExpeditionViewSet)
router.register('vehicules', VehiculeViewSet)
router.register('offres', OffreViewSet)
router.register('entreprises', EntrepriseViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('expeditions/', include('ExpeditionApp.urls')),
    path('offres/', include('OffreApp.urls')),
    path('vehicules/', include('VehiculeApp.urls')),
    path('entreprises/', include('EntrepriseApp.urls')),
    path('', RedirectView.as_view(url='/expeditions/expedition_list/')),
    path('login/',Loginview.as_view(template_name="login.html"), name="login"),
    path('logout/',LogoutView.as_view(template_name="login"), name="logout"),
    path('profil/', profilView, name="profil"),
    path('profil/modifier/', profilUpdateView, name="profil_update"),
    path('profil/supprimer/', profilDeleteView, name="profil_delete"),
    path ('inscription/',inscriptionView, name="inscription"),
]
