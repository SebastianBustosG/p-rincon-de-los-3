from decimal import Decimal
from django.test import TestCase
from core import tests as fixtures
from core.models import Colacion, Receta

class EdicionRecetasTests(TestCase):
    setUpTestData = classmethod(fixtures.ApiTests.setUpTestData.__func__)
    setUp = fixtures.ApiTests.setUp
    post = fixtures.ApiTests.post
    signin = fixtures.ApiTests.signin

    def formulario(self):
        state = self.client.get('/api/state/').json()
        dish = next(d for d in state['colaciones'] if d['id_colacion'] == self.dish.pk)
        return {**dish, 'ingredientes': [{'insumo_id': r['insumo_id'], 'cantidad': r['cantidad_necesaria_receta']} for r in state['recetas'] if r['colacion_id'] == self.dish.pk]}

    def test_editar_precio_con_ingredientes_cargados_desde_la_api(self):
        Receta.objects.filter(colacion=self.dish).update(cantidad_necesaria_receta=Decimal('0.2'))
        self.signin()
        data = self.formulario()
        data['precio_colacion'] = 4500
        response = self.post('dishes/save/', data)
        self.assertEqual(response.status_code, 200, response.content)
        self.assertEqual(Colacion.objects.get(pk=self.dish.pk).precio_colacion, 4500)
        self.assertEqual(Receta.objects.get(colacion=self.dish).cantidad_necesaria_receta, Decimal('0.200'))

    def test_editar_cantidad_decimal_y_recargar_receta(self):
        self.signin()
        for cantidad in ['0.123', '0,125', 0.2]:
            with self.subTest(cantidad=cantidad):
                data = self.formulario()
                data['ingredientes'][0]['cantidad'] = cantidad
                response = self.post('dishes/save/', data)
                self.assertEqual(response.status_code, 200, response.content)
                saved = Receta.objects.get(colacion=self.dish)
                self.assertEqual(saved.cantidad_necesaria_receta, Decimal(str(cantidad).replace(',', '.')))
                state = self.client.get('/api/state/').json()
                row = next(r for r in state['recetas'] if r['colacion_id'] == self.dish.pk)
                self.assertEqual(row['cantidad_necesaria_receta'], float(saved.cantidad_necesaria_receta))

    def test_error_en_receta_no_cambia_precio_ni_ingredientes(self):
        self.signin()
        before = Colacion.objects.get(pk=self.dish.pk).precio_colacion
        quantity = Receta.objects.get(colacion=self.dish).cantidad_necesaria_receta
        for invalid in ['0.1234', '0', '-1', 'NaN', None, True]:
            with self.subTest(invalid=invalid):
                data = self.formulario()
                data['precio_colacion'] = 9000
                data['ingredientes'][0]['cantidad'] = invalid
                response = self.post('dishes/save/', data)
                self.assertEqual(response.status_code, 400, response.content)
                self.assertEqual(Colacion.objects.get(pk=self.dish.pk).precio_colacion, before)
                self.assertEqual(Receta.objects.get(colacion=self.dish).cantidad_necesaria_receta, quantity)
