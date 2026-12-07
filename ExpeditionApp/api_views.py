import django_filters
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from OffreApp.serializers import OffreSerializer
from .models import Expedition
from .serializers import ExpeditionSerializer


class ExpeditionFilter(django_filters.FilterSet):
    """Bonus : date_souhaitee_after / date_souhaitee_before ("cette semaine")."""
    date_souhaitee = django_filters.DateFromToRangeFilter(field_name='date_souhaitee')

    class Meta:
        model = Expedition
        fields = ['statut', 'ville_depart', 'ville_arrivee', 'entreprise', 'date_souhaitee']


class ExpeditionViewSet(viewsets.ModelViewSet):
    queryset = Expedition.objects.all().order_by('-created_at')
    serializer_class = ExpeditionSerializer
    filterset_class = ExpeditionFilter
    search_fields = ['reference', 'description', 'ville_depart', 'ville_arrivee']
    ordering_fields = ['date_souhaitee', 'poids_kg', 'created_at']

    @action(detail=True, methods=['get'])
    def offres(self, request, pk=None):
        expedition = self.get_object()
        offres = expedition.offres.order_by('prix', 'delai_jours')
        return Response(OffreSerializer(offres, many=True).data)
