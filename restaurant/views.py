from rest_framework import generics, viewsets
from rest_framework.exceptions import NotFound
from rest_framework.permissions import AllowAny, IsAuthenticatedOrReadOnly
from .models import CategoriaMenu, InfoRestaurante, Plato
from .serializers import CategoriaMenuSerializer, InfoRestauranteSerializer, PlatoSerializer


class InfoRestauranteView(generics.RetrieveAPIView):
    """
    GET /api/restaurante/: datos del local como un objeto JSON.

    InfoRestaurante es un singleton, por eso la ruta no lleva id y se define
    a mano en restaurant/urls.py. Acceso público.
    """

    queryset = InfoRestaurante.objects.all()
    serializer_class = InfoRestauranteSerializer
    permission_classes = [AllowAny]

    def get_object(self):
        restaurante = self.get_queryset().first()

        # Si no existe responde 404. Devolver None generaría un 200 con campos vacíos.
        if restaurante is None:
            raise NotFound('No hay información del restaurante registrada.')

        # Mantiene la revisión de permisos que hace el get_object() original
        self.check_object_permissions(self.request, restaurante)
        return restaurante


class CategoriaMenuViewSet(viewsets.ReadOnlyModelViewSet):
    """
    GET /api/categorias/ y /api/categorias/<id>/: solo categorías activas.

    El orden (orden, nombre) viene de Meta.ordering del modelo. Acceso público.
    """

    queryset = CategoriaMenu.objects.filter(activa=True)
    serializer_class = CategoriaMenuSerializer
    permission_classes = [AllowAny]


class PlatoViewSet(viewsets.ModelViewSet):
    """
    CRUD de platos en /api/platos/ y /api/platos/<id>/.

    GET es público y devuelve el catálogo completo. 
    POST, PUT, PATCH y DELETE requieren un access token JWT en la cabecera Authorization: Bearer. select_related('categoria') trae la categoría en la misma consulta y evita N+1 por categoria_nombre.
    """

    queryset = Plato.objects.select_related('categoria')
    serializer_class = PlatoSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def perform_destroy(self, instance):
        # Guarda la referencia a la foto antes de borrar el registro
        imagen = instance.imagen
        instance.delete()

        # Django no borra el archivo al eliminar el registro, se borra aquí para no dejar fotos huérfanas en media/platos/
        # save=False evita que se vuelva a insertar el plato recién eliminado
        if imagen:
            imagen.delete(save=False)
