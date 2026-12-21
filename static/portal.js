'use strict';
// Aperfeiçoamento progressivo: formulário e paginação funcionam sem JavaScript.
const form = document.querySelector('#filtros');
const inicio = form.elements.inicio;
const fim = form.elements.fim;
function validarIntervalo() {
  fim.setCustomValidity(inicio.value && fim.value && +fim.value < +inicio.value
    ? 'O ano final deve ser igual ou posterior ao ano inicial.' : '');
}
for (const campo of [inicio,fim]) campo.addEventListener('input', validarIntervalo);
form.addEventListener('submit', () => { validarIntervalo(); });
if (location.hash === '#resultados') document.getElementById('resultados').focus();
