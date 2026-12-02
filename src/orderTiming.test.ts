import { test } from 'node:test';
import assert from 'node:assert/strict';
import { calcularMinutosPreparacion } from './orderTiming';
const inicio = '2026-12-02T12:00:00Z';
const fin = '2026-12-02T12:07:45Z';
test('el tiempo en curso avanza y nunca es negativo', () => {
  const pedido = { estado_pedido: 'En curso' as const, fecha_hora_pedido: inicio };
  assert.equal(calcularMinutosPreparacion(pedido, Date.parse('2026-12-02T12:03:00Z')), 3);
  assert.equal(calcularMinutosPreparacion(pedido, Date.parse('2026-12-02T12:09:00Z')), 9);
  assert.equal(calcularMinutosPreparacion(pedido, Date.parse('2026-12-02T11:59:00Z')), 0);
});
test('Listo y Entregado conservan la misma duración aunque pase un día', () => {
  for (const estado_pedido of ['Listo', 'Entregado', 'Cancelado'] as const) {
    const pedido = { estado_pedido, fecha_hora_pedido: inicio, fecha_fin_preparacion: fin };
    assert.equal(calcularMinutosPreparacion(pedido, Date.parse('2026-12-02T12:08:00Z')), 7);
    assert.equal(calcularMinutosPreparacion(pedido, Date.parse('2026-12-03T12:08:00Z')), 7);
  }
});
test('no inventa una duración para pedidos antiguos sin finalización', () => {
  for (const estado_pedido of ['Listo', 'Entregado', 'Cancelado'] as const) {
    assert.equal(calcularMinutosPreparacion({ estado_pedido, fecha_hora_pedido: inicio }), null);
  }
});
