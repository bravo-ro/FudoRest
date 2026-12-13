from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import CategoriaMenuViewSet, InfoRestauranteView, PlatoViewSet

# Genera las rutas de lista y detalle de cada ViewSet, más la raíz api/
router = DefaultRouter()
router.register('categorias', CategoriaMenuViewSet)
router.register('platos', PlatoViewSet)

urlpatterns = [
    # Ruta restaurante/ definida manualmente porque es un objeto único y no tiene id
    path('restaurante/', InfoRestauranteView.as_view(), name='restaurante'),
    path('', include(router.urls)),
]
