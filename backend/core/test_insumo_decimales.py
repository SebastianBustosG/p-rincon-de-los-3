from decimal import Decimal
from django.test import TestCase
from core import tests as fixtures
from core.models import Insumo

class InsumoDecimalTests(TestCase):
    setUpTestData = classmethod(fixtures.ApiTests.setUpTestData.__func__)
    setUp = fixtures.ApiTests.setUp
    post = fixtures.ApiTests.post
    signin = fixtures.ApiTests.signin

    def data(self, **changes):
        data = dict(id_insumo=self.supply.pk, nombre_insumo='Arroz', unidad_medida_insumo='kg', stock_actual_insumo='5.2', stock_minimo_insumo='3.1', costo_unitario='8500.50')
        data.update(changes)
        return data

    def test_editar_decimales_de_texto_coma_y_json_numerico(self):
        self.signin()
        for actual, minimo, costo in [('5.2','3.1','8500.50'),('5,2','3,1','8500,50'),(5.2,3.1,8500.1),('5.123','0.001','0.01'),('99999999999.999','0','999999999999.99')]:
            with self.subTest(actual=actual, minimo=minimo, costo=costo):
                response = self.post('supplies/save/', self.data(stock_actual_insumo=actual, stock_minimo_insumo=minimo, costo_unitario=costo))
                self.assertEqual(response.status_code,200,response.content)
                saved = Insumo.objects.get(pk=self.supply.pk)
                self.assertEqual(saved.stock_actual_insumo,Decimal(str(actual).replace(',','.')))
                self.assertEqual(saved.stock_minimo_insumo,Decimal(str(minimo).replace(',','.')))
                self.assertEqual(saved.costo_unitario,Decimal(str(costo).replace(',','.')))

    def test_alta_con_decimales_y_consulta(self):
        self.signin()
        data=self.data(nombre_insumo='Prueba decimal',stock_actual_insumo='5.2',stock_minimo_insumo='0.125')
        data.pop('id_insumo')
        response=self.post('supplies/save/',data)
        self.assertEqual(response.status_code,200,response.content)
        pk=response.json()['id_insumo']
        state=self.client.get('/api/state/').json()
        saved=next(i for i in state['insumos'] if i['id_insumo']==pk)
        self.assertEqual(saved['stock_actual_insumo'],5.2)
        self.assertEqual(saved['stock_minimo_insumo'],0.125)
        self.assertEqual(saved['costo_unitario'],8500.5)

    def test_limites_precision_y_errores_no_modifican_insumo(self):
        self.signin()
        before=Insumo.objects.values().get(pk=self.supply.pk)
        for changes in [dict(stock_actual_insumo='5.1234'),dict(stock_minimo_insumo='0.0001'),dict(costo_unitario='10.123'),dict(stock_actual_insumo='100000000000'),dict(costo_unitario='1000000000000'),dict(stock_actual_insumo=-1),dict(stock_minimo_insumo=-1),dict(costo_unitario=-1),dict(stock_actual_insumo='NaN'),dict(stock_actual_insumo='Infinity'),dict(stock_actual_insumo=True),dict(stock_actual_insumo=None),dict(stock_actual_insumo=''),dict(stock_actual_insumo='5,2.1')]:
            with self.subTest(changes=changes):
                response=self.post('supplies/save/',self.data(**changes))
                self.assertEqual(response.status_code,400,response.content)
                self.assertEqual(Insumo.objects.values().get(pk=self.supply.pk),before)
