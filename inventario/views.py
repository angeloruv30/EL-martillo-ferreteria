from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import F, Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from .forms import ClienteForm, ProductoForm
from .models import Cliente, Producto


class RangoPaginasMixin:
    """Agrega `page_range` (1 … 4 5 6 … 20) al contexto de un ListView paginado."""

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if context.get("is_paginated"):
            context["page_range"] = list(
                context["paginator"].get_elided_page_range(
                    context["page_obj"].number, on_each_side=1, on_ends=1
                )
            )
        return context


# ---------------------------------------------------------------------------
# Productos
# ---------------------------------------------------------------------------
class ProductoListView(RangoPaginasMixin, ListView):
    model = Producto
    context_object_name = "productos"
    paginate_by = 6

    def get_queryset(self):
        queryset = super().get_queryset().select_related("categoria")
        self.q = self.request.GET.get("q", "").strip()
        if self.q:
            queryset = queryset.filter(
                Q(nombre__icontains=self.q)
                | Q(codigo_barras__icontains=self.q)
                | Q(categoria__nombre__icontains=self.q)
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["q"] = self.q
        context["total_resultados"] = context["paginator"].count
        if self.request.user.is_authenticated:
            context["productos_stock_bajo"] = Producto.objects.filter(
                stock__lte=F("stock_minimo")
            ).count()
        return context


class AlertaStockBajoMixin:
    """Después de guardar, avisa si el producto quedó con stock bajo."""

    def form_valid(self, form):
        response = super().form_valid(form)
        producto = self.object
        if producto.stock_bajo:
            messages.warning(
                self.request,
                f"Atención: {producto.nombre} tiene solo {producto.stock} pieza(s) "
                f"(mínimo {producto.stock_minimo}). ¡Hay que reabastecer!",
            )
        return response


class InfoMessageMixin:
    """Como SuccessMessageMixin pero con nivel INFO (alert-info azul)."""

    info_message = ""

    def form_valid(self, form):
        response = super().form_valid(form)
        if self.info_message:
            messages.info(self.request, self.info_message % form.cleaned_data)
        return response


class ProductoCreateView(
    LoginRequiredMixin, AlertaStockBajoMixin, SuccessMessageMixin, CreateView
):
    model = Producto
    form_class = ProductoForm
    success_url = reverse_lazy("inventario:lista")
    success_message = "¡Producto %(nombre)s registrado correctamente!"


class ProductoUpdateView(
    LoginRequiredMixin, AlertaStockBajoMixin, InfoMessageMixin, UpdateView
):
    model = Producto
    form_class = ProductoForm
    success_url = reverse_lazy("inventario:lista")
    info_message = "¡Precios/Stock de %(nombre)s actualizados!"


class ProductoDeleteView(LoginRequiredMixin, DeleteView):
    model = Producto
    success_url = reverse_lazy("inventario:lista")

    def form_valid(self, form):
        nombre = self.object.nombre
        response = super().form_valid(form)
        messages.warning(self.request, f"El producto {nombre} fue retirado del inventario.")
        return response


# ---------------------------------------------------------------------------
# Clientes
# ---------------------------------------------------------------------------
class ClienteListView(LoginRequiredMixin, RangoPaginasMixin, ListView):
    model = Cliente
    context_object_name = "clientes"
    paginate_by = 10


class ClienteCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Cliente
    form_class = ClienteForm
    success_url = reverse_lazy("inventario:clientes")
    success_message = "¡Cliente %(nombre)s registrado correctamente!"


class ClienteUpdateView(LoginRequiredMixin, InfoMessageMixin, UpdateView):
    model = Cliente
    form_class = ClienteForm
    success_url = reverse_lazy("inventario:clientes")
    info_message = "¡Datos de %(nombre)s actualizados!"


class ClienteDeleteView(LoginRequiredMixin, DeleteView):
    model = Cliente
    success_url = reverse_lazy("inventario:clientes")

    def form_valid(self, form):
        nombre = self.object.nombre
        response = super().form_valid(form)
        messages.warning(self.request, f"El cliente {nombre} fue eliminado.")
        return response