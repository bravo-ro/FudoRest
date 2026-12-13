from rest_framework import serializers
from .models import CategoriaMenu, InfoRestaurante, Plato


class InfoRestauranteSerializer(serializers.ModelSerializer):
    class Meta:
        model = InfoRestaurante
        
        # Sin id porque es un singleton y el contrato no lo incluye
        fields = ['nombre_fantasia', 'direccion', 'telefono_reservas', 'horario_atencion', 'logo', 'abierto_ahora']


class CategoriaMenuSerializer(serializers.ModelSerializer):
    class Meta:
        model = CategoriaMenu
        fields = ['id', 'nombre', 'icono', 'orden', 'activa']


class PlatoSerializer(serializers.ModelSerializer):
    # Nombre de la categoría solo de lectura. Recorre la FK, por eso la view necesita select_related para evitar N+1
    categoria_nombre = serializers.ReadOnlyField(source='categoria.nombre')

    class Meta:
        model = Plato
        fields = ['id', 'codigo', 'nombre', 'descripcion', 'precio', 'imagen', 'disponible', 'es_vegano', 'categoria', 'categoria_nombre']

        # Evita que el precio se convierta a string en la representación JSON para respetar el contrato de la API.
        extra_kwargs = {'precio': {'coerce_to_string': False}}

    def validate_precio(self, value):
        if value <= 0:
            raise serializers.ValidationError('El precio debe ser mayor a cero.')
        return value

    def validate_codigo(self, value):
        if value.upper().endswith('-TST'):
            raise serializers.ValidationError('Codigo reservado para pruebas internas')
        return value
