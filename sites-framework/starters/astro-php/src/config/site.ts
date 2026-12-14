import generated from './site.generated.json';
export const SITE = {
  ...generated,
  ubicacion: 'Ciudad de ejemplo, México',
  asesor: {
    nombre: 'Nombre del asesor',
    cargo: 'Asesoría inmobiliaria',
    bio: 'Presenta aquí la experiencia, el proceso de trabajo y el valor que aporta la persona o el equipo.',
    imagen: '/img/demo/portrait.svg',
  },
  redes: {
    instagram: '#',
    facebook: '#',
    linkedin: '#',
  },
  navegacion: [
    { etiqueta: 'Propiedades', href: '/propiedades' },
    { etiqueta: 'Zonas', href: '/zonas/centro' },
    { etiqueta: 'Blog', href: '/blog' },
    { etiqueta: 'Contacto', href: '/contacto' },
  ],
} as const;

export function waLink(mensaje: string = SITE.waMensaje): string {
  return SITE.telefonoWa ? `https://wa.me/${SITE.telefonoWa}?text=${encodeURIComponent(mensaje)}` : '/contacto';
}

export function formatoPrecio(precio: number, moneda: string = SITE.moneda): string {
  return new Intl.NumberFormat(SITE.idioma, {
    style: 'currency',
    currency: moneda,
    maximumFractionDigits: 0,
  }).format(precio);
}
