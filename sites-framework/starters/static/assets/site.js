'use strict';
const form = document.querySelector('#consultation');
if (form) {
  const offer = document.querySelector('#offer');
  const summary = document.querySelector('#summary');
  const emit = (event) => window.dispatchEvent(new CustomEvent('sites:conversion', {detail: {event}}));
  document.querySelectorAll('[data-offer]').forEach(link => link.addEventListener('click', () => { offer.value = link.dataset.offer; }));
  form.addEventListener('submit', event => {
    event.preventDefault();
    const goal = document.querySelector('#goal').value.trim();
    const message = `Hola, ${form.dataset.brand}. Me interesa: ${offer.value}.${goal ? `\nMi objetivo: ${goal}` : ''}\nQuisiera confirmar alcance y disponibilidad.`;
    summary.textContent = message;
    document.querySelector('#actions').hidden = false;
    const phone = form.dataset.whatsapp;
    const link = document.querySelector('#whatsapp');
    if (/^[1-9]\d{7,14}$/.test(phone)) {
      link.href = `https://wa.me/${phone}?text=${encodeURIComponent(message)}`;
      link.hidden = false;
    }
    emit('message_prepared');
  });
  document.querySelector('#copy').addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(summary.textContent); document.querySelector('#contact-status').textContent = 'Mensaje copiado. Todavía no se ha enviado.'; emit('message_copied'); }
    catch { document.querySelector('#contact-status').textContent = 'Selecciona y copia el resumen manualmente. Todavía no se ha enviado.'; }
  });
  document.querySelector('#whatsapp').addEventListener('click', () => emit('contact_channel_opened'));
}
