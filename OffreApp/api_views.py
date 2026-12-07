from rest_framework import viewsets

from .models import Offre
from .serializers import OffreSerializer


class OffreViewSet(viewsets.ModelViewSet):
    queryset = Offre.objects.all().order_by('-created_at')
    serializer_class = OffreSerializer
    filterset_fields = ['expedition', 'statut', 'transporteur']
    ordering_fields = ['prix', 'delai_jours', 'date_proposition']
