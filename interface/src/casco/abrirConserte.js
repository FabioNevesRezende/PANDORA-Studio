// PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
// SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
// abre a janela Conserte o PANDORA (casco/Conserte.jsx) de qualquer tela, sem importar a janela (e o CSS do chat) junto.
// id: um conserto sugerido pelo chat de suporte; texto: o bug escrito no cartão do Início, que vai sozinho para o chat
export const EVENTO_CONSERTE = "pandora:conserte";
export const abrirConserte = (id, texto) =>
  window.dispatchEvent(new CustomEvent(EVENTO_CONSERTE, { detail: { id: id || null, texto: texto || "" } }));
