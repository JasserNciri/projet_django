from datetime import date

from rest_framework import serializers

from config.serializer_mixins import ModelCleanMixin
from .models import Expedition


class ExpeditionSerializer(ModelCleanMixin, serializers.ModelSerializer):
    class Meta:
        model = Expedition
        fields = '__all__'
        read_only_fields = ['reference', 'created_at', 'updated_at']

    def validate_date_souhaitee(self, value):
        if value < date.today():
            raise serializers.ValidationError("La date souhaitée ne peut pas être dans le passé.")
        return value

    def validate(self, attrs):
        depart = attrs.get('ville_depart', getattr(self.instance, 'ville_depart', None))
        arrivee = attrs.get('ville_arrivee', getattr(self.instance, 'ville_arrivee', None))
        if depart and arrivee and depart.strip().lower() == arrivee.strip().lower():
            raise serializers.ValidationError(
                "La ville de départ et la ville d'arrivée doivent être différentes.")
        # règles du modèle (clean) via le mixin
        return super().validate(attrs)
