from django.contrib import admin
from .models import CategoriaMenu, InfoRestaurante, Plato


@admin.register(InfoRestaurante)
class InfoRestauranteAdmin(admin.ModelAdmin):
    list_display = ['nombre_fantasia', 'telefono_reservas', 'abierto_ahora']
    list_editable = ['abierto_ahora']

    def has_add_permission(self, request):
        # Oculta el botón "Añadir" cuando el registro ya existe para limitarlo a uno solo
        return not InfoRestaurante.objects.exists()


class PlatoInline(admin.TabularInline):
    model = Plato
    fields = ['codigo', 'nombre', 'precio', 'disponible', 'es_vegano']
    extra = 1
    show_change_link = True   # Muestra un enlace al formulario del plato


@admin.register(CategoriaMenu)
class CategoriaMenuAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'icono', 'orden', 'activa']
    list_editable = ['orden', 'activa']
    inlines = [PlatoInline]


@admin.register(Plato)
class PlatoAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'categoria', 'precio', 'disponible', 'es_vegano']
    list_editable = ['disponible']
    list_filter = ['categoria', 'disponible', 'es_vegano']
    search_fields = ['codigo', 'nombre', 'categoria__nombre']
