from rest_framework import viewsets

from .models import Entreprise
from .serializers import EntrepriseSerializer


class EntrepriseViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Entreprise.objects.all().order_by('-created_at')
    serializer_class = EntrepriseSerializer
    filterset_fields = ['type_entreprise']
    search_fields = ['raison_sociale', 'matricule_fiscale']
