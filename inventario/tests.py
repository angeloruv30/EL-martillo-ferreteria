from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Categoria, Cliente, Producto


class BaseTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user("ana", password="clave-segura-123")
        cls.herr = Categoria.objects.create(nombre="Herramientas")
        cls.pint = Categoria.objects.create(nombre="Pinturas")
        for i in range(8):
            Producto.objects.create(
                nombre=f"Herramienta {i:02d}", codigo_barras=f"750{i:010d}",
                categoria=cls.herr, precio="10.00", stock=20,
            )
        Producto.objects.create(
            nombre="Brocha", codigo_barras="9990000000001",
            categoria=cls.pint, precio="50.00", stock=20,
        )

    def login(self):
        self.client.login(username="ana", password="clave-segura-123")


class SeguridadTests(BaseTestCase):
    def test_catalogo_es_publico(self):
        self.assertEqual(self.client.get(reverse("inventario:lista")).status_code, 200)

    def test_nuevo_producto_redirige_a_login(self):
        url = reverse("inventario:nuevo")
        self.assertEqual(url, "/inventario/nuevo/")
        response = self.client.get(url)
        self.assertRedirects(response, f"/accounts/login/?next={url}")

    def test_editar_eliminar_y_clientes_requieren_login(self):
        p = Producto.objects.first()
        for name, args in [
            ("inventario:editar", [p.pk]),
            ("inventario:eliminar", [p.pk]),
            ("inventario:clientes", []),
            ("inventario:cliente_nuevo", []),
        ]:
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(name, args=args)).status_code, 302)

    def test_navbar_condicional(self):
        html = self.client.get(reverse("inventario:lista")).content.decode()
        self.assertIn("Iniciar Sesión", html)
        self.assertNotIn("+ Nuevo Producto", html)
        self.login()
        html = self.client.get(reverse("inventario:lista")).content.decode()
        self.assertIn("Hola, ana", html)
        self.assertIn("+ Nuevo Producto", html)
        self.assertIn("Cerrar Sesión", html)


class CatalogoYBuscadorTests(BaseTestCase):
    def test_paginacion_de_6(self):
        r1 = self.client.get(reverse("inventario:lista"))
        r2 = self.client.get(reverse("inventario:lista"), {"page": 2})
        self.assertEqual(len(r1.context["productos"]), 6)
        self.assertEqual(len(r2.context["productos"]), 3)

    def test_busqueda_por_nombre(self):
        r = self.client.get(reverse("inventario:lista"), {"q": "brocha"})
        self.assertEqual([p.nombre for p in r.context["productos"]], ["Brocha"])

    def test_busqueda_por_codigo_de_barras(self):
        r = self.client.get(reverse("inventario:lista"), {"q": "9990000000001"})
        self.assertEqual(r.context["total_resultados"], 1)

    def test_busqueda_por_categoria(self):
        r = self.client.get(reverse("inventario:lista"), {"q": "herramientas"})
        self.assertEqual(r.context["total_resultados"], 8)

    def test_paginacion_conserva_q(self):
        r = self.client.get(reverse("inventario:lista"), {"q": "herramienta"})
        self.assertContains(r, "?page=2&q=herramienta")

    def test_boton_limpiar_solo_con_busqueda(self):
        self.assertNotContains(self.client.get(reverse("inventario:lista")), "Limpiar búsqueda")
        self.assertContains(
            self.client.get(reverse("inventario:lista"), {"q": "x"}), "Limpiar búsqueda"
        )


class CrudYMensajesTests(BaseTestCase):
    def _datos(self, **extra):
        datos = {
            "nombre": "Pinza", "codigo_barras": "123456", "categoria": self.herr.pk,
            "precio": "99.50", "stock": 20, "stock_minimo": 5, "descripcion": "",
        }
        datos.update(extra)
        return datos

    def _mensajes(self, response):
        return [(m.level_tag, str(m)) for m in response.context["messages"]]

    def test_crear_muestra_alert_success(self):
        self.login()
        r = self.client.post(reverse("inventario:nuevo"), self._datos(), follow=True)
        self.assertIn(("success", "¡Producto Pinza registrado correctamente!"), self._mensajes(r))

    def test_crear_con_stock_bajo_agrega_alert_warning(self):
        self.login()
        r = self.client.post(reverse("inventario:nuevo"), self._datos(stock=2), follow=True)
        niveles = [n for n, _ in self._mensajes(r)]
        self.assertEqual(niveles, ["success", "warning"])

    def test_editar_muestra_alert_info(self):
        self.login()
        p = Producto.objects.first()
        r = self.client.post(
            reverse("inventario:editar", args=[p.pk]),
            self._datos(nombre="Nuevo nombre", codigo_barras=p.codigo_barras),
            follow=True,
        )
        self.assertIn(("info", "¡Precios/Stock de Nuevo nombre actualizados!"), self._mensajes(r))

    def test_eliminar_requiere_confirmacion_y_muestra_warning(self):
        self.login()
        p = Producto.objects.first()
        url = reverse("inventario:eliminar", args=[p.pk])
        self.assertContains(self.client.get(url), "¿Eliminar este producto?")
        self.assertTrue(Producto.objects.filter(pk=p.pk).exists())
        r = self.client.post(url, follow=True)
        self.assertFalse(Producto.objects.filter(pk=p.pk).exists())
        self.assertIn(("warning", f"El producto {p.nombre} fue retirado del inventario."),
                      self._mensajes(r))

    def test_crud_cliente(self):
        self.login()
        r = self.client.post(
            reverse("inventario:cliente_nuevo"), {"nombre": "Luis", "telefono": "1"}, follow=True
        )
        self.assertEqual(Cliente.objects.count(), 1)
        self.assertEqual(self._mensajes(r)[0][0], "success")