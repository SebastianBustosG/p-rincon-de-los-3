import { test } from 'node:test';
import assert from 'node:assert/strict';
import { crearEnlacesWhatsApp, TELEFONO_WHATSAPP } from './whatsapp';

test('el contacto predeterminado es el del local y ambos enlaces usan el mismo receptor', () => {
  assert.equal(TELEFONO_WHATSAPP, '56958227317');
  const enlaces = crearEnlacesWhatsApp('Pedido #PED-1');
  assert.equal(new URL(enlaces.aplicacion).searchParams.get('phone'), TELEFONO_WHATSAPP);
  assert.equal(new URL(enlaces.navegador).pathname, `/${TELEFONO_WHATSAPP}`);
});

test('app y navegador conservan exactamente el mensaje, fecha y número de orden', () => {
  const mensaje = 'Pedido #PED-42\nFecha: 02/12/2026\nMaría Pérez & González + consulta? $5.800';
  const enlaces = crearEnlacesWhatsApp(mensaje);
  for (const enlace of Object.values(enlaces)) {
    assert.equal(new URL(enlace).searchParams.get('text'), mensaje);
  }
  assert.equal(new URL(enlaces.aplicacion).protocol, 'whatsapp:');
  assert.equal(new URL(enlaces.navegador).protocol, 'https:');
});
