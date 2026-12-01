from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from inventario.models import Categoria, Cliente, Producto

CATEGORIAS = ["Herramientas", "Pinturas", "Plomería", "Eléctrico", "Refacciones auto"]

# (nombre, código de barras, categoría, precio, stock, stock_minimo)
PRODUCTOS = [
    ("Martillo de uña 16 oz", "7501000000011", "Herramientas", "189.90", 25, 5),
    ("Desarmador Phillips #2", "7501000000028", "Herramientas", "45.00", 60, 10),
    ("Llave inglesa 10 pulgadas", "7501000000035", "Herramientas", "159.50", 3, 5),
    ("Taladro percutor 1/2", "7501000000042", "Herramientas", "1299.00", 8, 3),
    ("Pintura vinílica blanca 19 L", "7501000000059", "Pinturas", "1450.00", 12, 4),
    ("Brocha de 4 pulgadas", "7501000000066", "Pinturas", "62.00", 40, 8),
    ("Tubo PVC hidráulico 1/2 pulgada", "7501000000073", "Plomería", "78.00", 0, 10),
    ("Llave mezcladora cromada", "7501000000080", "Plomería", "420.00", 15, 4),
    ("Cinta teflón", "7501000000097", "Plomería", "12.50", 150, 30),
    ("Cable THW calibre 12 (100 m)", "7501000000103", "Eléctrico", "1180.00", 9, 3),
    ("Foco LED 9W", "7501000000110", "Eléctrico", "35.00", 200, 40),
    ("Balatas delanteras compactos", "7501000000127", "Refacciones auto", "560.00", 14, 4),
    ("Filtro de aceite universal", "7501000000134", "Refacciones auto", "95.00", 4, 6),
    ("Batería 12V 45Ah", "7501000000141", "Refacciones auto", "1890.00", 6, 2),
]

CLIENTES = [
    ("Juan Pérez", "5512345678", "juan@example.com", "Av. Reforma 123, CDMX"),
    ("Constructora Ayala S.A.", "5587654321", "compras@ayala.example.com", "Calle 5 de Mayo 45"),
    ("María López", "5599887766", "", ""),
]


class Command(BaseCommand):
    help = "Carga datos de demostración (productos, clientes y un empleado de prueba)."

    def handle(self, *args, **options):
        categorias = {
            nombre: Categoria.objects.get_or_create(nombre=nombre)[0] for nombre in CATEGORIAS
        }
        for nombre, codigo, cat, precio, stock, minimo in PRODUCTOS:
            Producto.objects.get_or_create(
                codigo_barras=codigo,
                defaults=dict(
                    nombre=nombre,
                    categoria=categorias[cat],
                    precio=precio,
                    stock=stock,
                    stock_minimo=minimo,
                ),
            )
        for nombre, tel, email, direccion in CLIENTES:
            Cliente.objects.get_or_create(
                nombre=nombre,
                defaults=dict(telefono=tel, email=email, direccion=direccion),
            )

        User = get_user_model()
        if not User.objects.filter(username="empleado").exists():
            User.objects.create_user(username="empleado", password="Martillo2025!")
            self.stdout.write("Empleado de prueba creado: empleado / Martillo2025!")

        self.stdout.write(self.style.SUCCESS(
            f"Datos cargados: {Producto.objects.count()} productos, "
            f"{Cliente.objects.count()} clientes."
        ))