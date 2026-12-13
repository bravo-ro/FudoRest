from django.db import models


class InfoRestaurante(models.Model):
    nombre_fantasia = models.CharField('nombre de fantasía', max_length=100)
    direccion = models.CharField('dirección', max_length=200)
    telefono_reservas = models.CharField('teléfono de reservas', max_length=30)
    horario_atencion = models.CharField('horario de atención', max_length=100)
    logo = models.ImageField(upload_to='logos/', blank=True)
    abierto_ahora = models.BooleanField('abierto ahora', default=True)

    class Meta:
        verbose_name = 'información del restaurante'
        verbose_name_plural = 'información del restaurante'

    def __str__(self):
        return self.nombre_fantasia


class CategoriaMenu(models.Model):
    nombre = models.CharField(max_length=80, unique=True)
    icono = models.CharField('ícono', max_length=10, blank=True)
    orden = models.PositiveIntegerField(default=0)
    activa = models.BooleanField(default=True)  

    class Meta:
        ordering = ['orden', 'nombre']
        verbose_name = 'categoría de menú'
        verbose_name_plural = 'categorías de menú'

    def __str__(self):
        return self.nombre


class Plato(models.Model):
    codigo = models.CharField('código', max_length=30, unique=True)
    nombre = models.CharField(max_length=120)
    descripcion = models.TextField('descripción', blank=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    imagen = models.ImageField(upload_to='platos/', blank=True)
    disponible = models.BooleanField(default=True)
    es_vegano = models.BooleanField('es vegano', default=False)
    categoria = models.ForeignKey(CategoriaMenu, on_delete=models.CASCADE, related_name='platos', verbose_name='categoría')

    class Meta:
        ordering = ['categoria__orden', 'nombre']
        verbose_name = 'plato'
        verbose_name_plural = 'platos'

    def __str__(self):
        return f'{self.nombre} ({self.codigo})'