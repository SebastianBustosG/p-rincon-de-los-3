from datetime import timedelta
from unittest.mock import patch
from django.test import TestCase
from django.utils import timezone
from core.tests import ApiTests
from core.models import Pedido

class TiempoPreparacionTests(TestCase):
    setUpTestData = classmethod(ApiTests.setUpTestData.__func__)
    setUp = ApiTests.setUp
    post = ApiTests.post
    signin = ApiTests.signin
    payload = ApiTests.payload

    def nuevo(self):
        response = self.post('orders/', self.payload())
        self.assertEqual(response.status_code, 200)
        pedido = Pedido.objects.get(pk=response.json()['pedido']['id_pedido'])
        return pedido, f'orders/{pedido.pk}/status/'

    def test_listo_entregado_y_reintentos_conservan_fecha(self):
        pedido, route = self.nuevo()
        listo = pedido.fecha_hora_pedido + timedelta(minutes=7, seconds=45)
        self.signin()
        with patch('core.views.timezone.now', return_value=listo):
            self.assertEqual(self.post(route, {'estado': 'Listo'}).status_code, 200)
        pedido.refresh_from_db()
        self.assertEqual(pedido.fecha_fin_preparacion, listo)
        with patch('core.views.timezone.now', return_value=listo + timedelta(days=1)):
            self.assertEqual(self.post(route, {'estado': 'Listo'}).status_code, 200)
            self.assertEqual(self.post(route, {'estado': 'Entregado'}).status_code, 200)
            self.assertEqual(self.post(route, {'estado': 'Entregado'}).status_code, 200)
        pedido.refresh_from_db()
        self.assertEqual(pedido.fecha_fin_preparacion, listo)
        state = self.client.get('/api/state/').json()
        self.assertEqual(state['pedidos'][0]['fecha_fin_preparacion'], listo.isoformat())

    def test_volver_en_curso_reanuda_y_cancelar_detiene(self):
        pedido, route = self.nuevo()
        self.signin()
        self.post(route, {'estado': 'Listo'})
        self.post(route, {'estado': 'En curso'})
        pedido.refresh_from_db()
        self.assertIsNone(pedido.fecha_fin_preparacion)
        cancelacion = timezone.now() + timedelta(minutes=10)
        with patch('core.views.timezone.now', return_value=cancelacion):
            self.assertEqual(self.post(route, {'estado': 'Cancelado', 'reponer_insumos': False}).status_code, 200)
        pedido.refresh_from_db()
        self.assertEqual(pedido.fecha_fin_preparacion, cancelacion)

    def test_pedido_antiguo_entregado_no_inventa_fecha(self):
        pedido, route = self.nuevo()
        Pedido.objects.filter(pk=pedido.pk).update(estado_pedido='Entregado')
        self.signin()
        self.assertEqual(self.post(route, {'estado': 'Entregado'}).status_code, 200)
        pedido.refresh_from_db()
        self.assertIsNone(pedido.fecha_fin_preparacion)
