// Contacto compartido por la confirmación de pedidos y el pie institucional.
const telefonoConfigurado = (import.meta.env?.VITE_WHATSAPP_NUMBER || '').replace(/[^0-9]/g, '');
export const TELEFONO_WHATSAPP = /^56[0-9]{9}$/.test(telefonoConfigurado)
  ? telefonoConfigurado
  : '56958227317';

export function crearEnlacesWhatsApp(mensaje: string) {
  const texto = encodeURIComponent(mensaje);
  return {
    aplicacion: `whatsapp://send?phone=${TELEFONO_WHATSAPP}&text=${texto}`,
    navegador: `https://wa.me/${TELEFONO_WHATSAPP}?text=${texto}`,
  };
}
