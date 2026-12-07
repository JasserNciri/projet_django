from rest_framework import serializers

from config.serializer_mixins import ModelCleanMixin
from .models import Offre


class OffreSerializer(ModelCleanMixin, serializers.ModelSerializer):
    class Meta:
        model = Offre
        fields = '__all__'
        read_only_fields = ['statut', 'date_proposition', 'created_at', 'updated_at']
