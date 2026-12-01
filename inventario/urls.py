from django.urls import path

from . import views

app_name = "inventario"

urlpatterns = [
    path("", views.ProductoListView.as_view(), name="lista"),
    path("nuevo/", views.ProductoCreateView.as_view(), name="nuevo"),
    path("<int:pk>/editar/", views.ProductoUpdateView.as_view(), name="editar"),
    path("<int:pk>/eliminar/", views.ProductoDeleteView.as_view(), name="eliminar"),
    path("clientes/", views.ClienteListView.as_view(), name="clientes"),
    path("clientes/nuevo/", views.ClienteCreateView.as_view(), name="cliente_nuevo"),
    path("clientes/<int:pk>/editar/", views.ClienteUpdateView.as_view(), name="cliente_editar"),
    path("clientes/<int:pk>/eliminar/", views.ClienteDeleteView.as_view(), name="cliente_eliminar"),
]