from django.contrib import admin

from .models import Categoria, Cliente, Producto


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "descripcion")
    search_fields = ("nombre",)


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "codigo_barras", "categoria", "precio", "stock", "stock_minimo")
    list_filter = ("categoria",)
    search_fields = ("nombre", "codigo_barras", "categoria__nombre")
    list_editable = ("precio", "stock")
    list_select_related = ("categoria",)


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ("nombre", "telefono", "email")
    search_fields = ("nombre", "telefono", "email")