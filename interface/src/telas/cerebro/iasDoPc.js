// PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
// SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
// As IAs que o servidor achou neste PC (config.inteligencia.ias_do_pc) e o rótulo dos modelos grátis.
// O PANDORA não abre o login de ninguém: só lê o que o servidor devolve (pedido de 16/12/2026).

// o programa de um valor de IA: fable/sonnet/opus/haiku contam como o claude; "codex:modelo" é o codex
export const prog = m => (!m ? "" : ["claude", "fable", "sonnet", "opus", "haiku"].includes(m) ? "claude" : m.split(":")[0]);

export const rotuloModelo = (id, gratis) => (gratis ? `${id} (FREE)` : id);

// fonte: a lista de useIasDoPc (com os modelos da conta) ou o config (lista rápida, sem os modelos)
const listaDe = fonte => (Array.isArray(fonte) ? fonte : ((fonte || {}).inteligencia || {}).ias_do_pc || []);
export const iaDoPc = (fonte, id) => listaDe(fonte).find(x => x.id === id) || null;
export const planoDe = (fonte, id) => (iaDoPc(fonte, id) || {}).plano || "";

// só os programas do PC podem faltar; agente, OpenAI, OpenRouter e modelo local nunca são marcados
const PROGRAMAS_DO_PC = ["claude", "codex", "antigravity", "opencode"];
export function foraDoPc(config, valor) {
  const k = prog(valor), pr = (((config || {}).inteligencia) || {}).programas;
  return !!pr && PROGRAMAS_DO_PC.includes(k) && pr[k] === false;
}
