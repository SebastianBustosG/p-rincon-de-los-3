import type { Pedido } from './types';

// Los pedidos históricos sin una fecha de fin no tienen una duración recuperable.
export function calcularMinutosPreparacion(
  pedido: Pick<Pedido, 'estado_pedido' | 'fecha_hora_pedido' | 'fecha_fin_preparacion'>,
  ahora: number = Date.now(),
): number | null {
  const fin = pedido.estado_pedido === 'En curso'
    ? ahora
    : pedido.fecha_fin_preparacion ? new Date(pedido.fecha_fin_preparacion).getTime() : null;
  const inicio = new Date(pedido.fecha_hora_pedido).getTime();
  if (fin === null || !Number.isFinite(inicio) || !Number.isFinite(fin)) return null;
  return Math.max(0, Math.floor((fin - inicio) / 60000));
}
