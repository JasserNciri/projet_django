import copy

from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers


class ModelCleanMixin:
    """Fait appliquer par le serializer le clean() du modèle (erreur -> 400)."""

    def validate(self, attrs):
        attrs = super().validate(attrs)
        Model = self.Meta.model
        instance = copy.copy(self.instance) if self.instance else Model()
        for field, value in attrs.items():
            setattr(instance, field, value)
        try:
            instance.clean()
        except DjangoValidationError as exc:
            if hasattr(exc, 'error_dict'):
                raise serializers.ValidationError(exc.message_dict)
            raise serializers.ValidationError(exc.messages)
        return attrs
