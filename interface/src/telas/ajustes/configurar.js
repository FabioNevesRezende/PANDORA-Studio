// PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
// SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
// "Configure para mim" (pedido de 16/12/2026): o roteiro fixo do chat, sem tela nem servidor (testes/test_configurar.py).
// A lista das chaves é a mesma da tela Conexões e APIs (servicos.js); aqui só a ordem, o que falta e o que o chat responde.
import { S, TODOS } from "../conexoes/servicos.js";
import { planoDe } from "../cerebro/iasDoPc.js";

// as IAs que trabalham pelo plano da pessoa, sem chave; quais estão no PC vem de config.inteligencia.programas.
// Os nomes também estão em ALVOS (conexoes/servicos.js) e em dadosCerebros.js: mudou o que uma faz, confira lá.
export const IAS = [
  ["claude", "Claude Code", "escreve o roteiro, conversa com a Pandora e faz os Shorts do Mini Painel"],
  ["codex", "Codex", "escreve e revisa o roteiro, faz os Shorts do Mini Painel e pode operar o PANDORA"],
  ["antigravity", "Antigravity", "escreve o roteiro, faz os Shorts do Mini Painel e pode operar o PANDORA"],
  ["opencode", "OpenCode", "escreve o roteiro, faz os Shorts do Mini Painel e pode ser a IA guia que produz o vídeo pelo PANDORA"],
];
// quando só existe a versão que não serve (o Claude de dentro do app, o editor do Antigravity sem o agy), o servidor explica
// o que instalar (com o comando); o chat mostra antes uma frase curta
const SO_O_APP = { claude: "claude_so_do_app", antigravity: "antigravity_so_o_app" };
export const SO_O_APP_CURTO = {
  claude: "só achei o Claude que vem dentro do app, e ele não funciona sozinho",
  antigravity: "só achei o editor do Antigravity; falta o programa que conversa com o PANDORA",
};

// fora do chat: o Pexels parou de dar chave nova (14/11); quem é opcional (Openverse) funciona sem chave
const FORA = new Set(["pexels"]);
// as de chave grátis vêm primeiro; o resto é pago ou por assinatura e só entra se a pessoa quiser
const GRATIS = ["gemini", "groq", "pixabay", "unsplash", "europeana", "mapillary"];
export const ehGratis = s => GRATIS.includes(s.id);
const lugar = s => (ehGratis(s) ? GRATIS.indexOf(s.id) : GRATIS.length);

// para que serve cada chave, dito para quem nunca configurou nada (a tela Conexões usa o texto técnico de servicos.js)
export const PARA_QUE = {
  gemini: "faz imagens, narra com a voz do Gemini e acerta os tempos da legenda",
  groq: "escreve a legenda do vídeo pela internet, bom para PC sem placa de vídeo forte",
  pixabay: "traz fotos e vídeos de banco para ilustrar o seu vídeo",
  unsplash: "traz fotos de banco que podem ir em vídeo monetizado",
  europeana: "traz fotos de museus da Europa (só as que podem ir em vídeo monetizado)",
  mapillary: "traz fotos de rua do lugar exato que o vídeo cita (o crédito do autor vai junto)",
  epidemic: "narra com a sua voz ou a do catálogo e traz música e efeitos; usa a sua assinatura",
  fish: "narra o vídeo na nuvem com as vozes da biblioteca; cobra na sua conta (o modelo s2.1-pro-free é grátis)",
  elevenlabs: "narra o vídeo na nuvem com as vozes da sua conta; cobra na sua conta",
  google_tts: "narra o vídeo na nuvem com as vozes do Google; cobra na sua conta do Google Cloud",
  openai: "escreve o roteiro e faz imagens pela API oficial; cobra na sua conta",
  openrouter: "escreve o roteiro com vários modelos de IA; cobra na sua conta",
};
export const paraQue = s => PARA_QUE[s.id] || s.q;

// o que copiar quando a página do serviço não é só "criar a chave"
export const DICA = {
  pixabay: "Com a conta aberta, a chave aparece na própria página, no item key.",
  unsplash: "Crie um aplicativo (New Application) e copie a Access Key, não a Secret Key.",
  europeana: "Crie a conta e confirme o e-mail; depois, no menu ao lado do seu nome, abra Manage API key, marque o aceite dos termos e clique em Request a personal API key.",
  mapillary: "Registre um aplicativo (nome e descrição à vontade; se pedir um endereço, use https://localhost; basta a permissão de leitura) e copie o Client Token, que começa com MLY|.",
};
export const passo3 = s => (DICA[s.id] ? `${DICA[s.id]} Depois cole aqui embaixo.`
  : "Copie a chave assim que ela aparecer (muitos sites só mostram uma vez) e cole aqui embaixo.");

// "1 paga", "2 pagas": o chat conta em português
export const contar = (n, um, varios) => `${n} ${n === 1 ? um : varios}`;

export function servicosComChave() {
  const lista = TODOS.filter(s => s.chave && s.url && !s.pendente && !s.opcional && !FORA.has(s.id));
  return lista.map((s, i) => [s, i]).sort((a, b) => lugar(a[0]) - lugar(b[0]) || a[1] - b[1]).map(([s]) => s);
}

// config: a leitura de /api/config (cada chave vem só como true/false); pulados: ids que a pessoa pulou
export function roteiro(config, pulados) {
  const tem = s => !!(config && config[s.chave]);
  const todos = servicosComChave();
  return {
    ja: todos.filter(tem),
    faltam: todos.filter(s => !tem(s) && !pulados.includes(s.id)),
    pulados: todos.filter(s => !tem(s) && pulados.includes(s.id)),
  };
}

// ias: a lista de useIasDoPc, com os modelos da conta (sem ela, o plano rápido do config)
export function iasNoPc(config, ias = config) {
  const ia = (config && config.inteligencia) || {};
  const p = ia.programas || {};
  return IAS.map(([id, nome, faz]) => {
    const aviso = (!p[id] && ia[SO_O_APP[id]]) || "";
    return { id, nome, faz, tem: !!p[id], aviso, curto: aviso ? SO_O_APP_CURTO[id] : "", plano: p[id] ? planoDe(ias, id) : "" };
  });
}

// res: o { teste: {ok, msg} } de cada teste do serviço, como devolve useConexoes().testar; vazio = serviço sem teste
export function veredito(res) {
  const lista = Object.values(res || {});
  const ruim = lista.find(t => !t.ok);
  if (ruim) return { como: "falhou", msg: ruim.msg || "" };
  return { como: lista.length ? "ok" : "guardada", msg: "" };
}

export const RESPOSTA = {
  ok: "Funcionou: está conectada.",
  guardada: "Guardei. Este serviço não tem teste; ele é usado na próxima produção.",
  falhou: "Ficou guardada, mas o teste não passou. Você pode trocar depois em Conexões e APIs.",
  apagou: "Apaguei a chave que não passou no teste. Fica para depois.",
  pulei: "Tudo bem, fica para depois.",
};
// o teste só confere a chave: nas pagas, a conta ainda precisa de saldo ou assinatura para a produção andar
const SALDO = "Para usar, a conta do site precisa ter saldo ou assinatura.";

// a resposta da Pandora depois de cada chave (f: o que a conversa guardou, nunca a chave)
export function resposta({ id, como, msg }) {
  const conectou = como === "ok" || como === "guardada";
  return [RESPOSTA[como] + (msg ? ` (${msg})` : ""), conectou && S[id] && !ehGratis(S[id]) ? SALDO : ""].filter(Boolean).join(" ");
}

// a chave nunca aparece inteira na conversa: só os 4 últimos caracteres
export const fimDaChave = k => "••••" + String(k).trim().slice(-4);

export const siteDe = s => new URL(s.url).origin;

// os ids pulados ficam no navegador (nunca a chave): a pessoa fecha a tela e continua de onde parou
const GUARDA = "pandora.configurar.pulados";
export function lerPulados(guarda = globalThis.localStorage) {
  try {
    const v = JSON.parse(guarda.getItem(GUARDA) || "[]");
    return Array.isArray(v) ? v.filter(x => typeof x === "string") : [];
  } catch {
    return [];
  }
}
export function gravarPulados(ids, guarda = globalThis.localStorage) {
  try { guarda.setItem(GUARDA, JSON.stringify([...new Set(ids)])); } catch { /* navegador sem armazenamento: só não lembra */ }
}
