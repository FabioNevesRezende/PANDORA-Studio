// PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
// SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
// Gera imagem no ChatGPT ou no Google Flow pela conta de quem usa, num navegador com perfil próprio do PANDORA
// (runtime/navegador_ia). O login NÃO passa por aqui: pandora/midia.py abre o navegador como programa comum (o Google
// recusa login em navegador automatizado, achado 1.1 da Beta 2); aqui só se usa a sessão que ficou no perfil.
// Uso: node gerar_navegador.mjs job.json   (job: {navegador, perfil, provedor, site, prompt, destino, conferir?, espera_s?, referencia?})
// conferir: só abre o site e diz se o perfil está logado (depois do login). referencia: imagens enviadas junto com o
// pedido (ex.: a folha do personagem, para manter o rosto igual).
// Saída: uma linha JSON {ok, arquivo, segundos} ou {ok:false, erro}. Verificação de robô = para e avisa.
import fs from "node:fs";
import { chromium } from "playwright-core";

const job = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const t0 = Date.now();
const sair = (o, cod = 0) => { process.stdout.write(JSON.stringify({ ...o, segundos: (Date.now() - t0) / 1000 }) + "\n"); process.exit(cod); };
const NOME = { chatgpt: "ChatGPT", flow: "Flow" }[job.provedor];
if (!NOME || !job.site) sair({ ok: false, erro: `provedor desconhecido: ${job.provedor}` }, 2);

// o navegador já instalado no PC (Brave, Chrome ou Edge), nunca um baixado; sem a faixa "controlado por software" e sem a
// de "sinalização não suportada" (a swiftshader do Playwright, que ainda jogava o desenho 3D no processador)
const ctx = await chromium.launchPersistentContext(job.perfil, { executablePath: job.navegador, headless: false, viewport: null,
  ignoreDefaultArgs: ["--enable-automation", "--enable-unsafe-swiftshader"],
  args: ["--no-first-run", "--no-default-browser-check", "--window-size=1400,900",
         "--disable-blink-features=AutomationControlled"] })  // sem o sinal de automação (medido 13/12: sem ele o
// Cloudflare desafia a página toda e a sessão do perfil nunca é vista; é o mesmo espírito da faixa removida acima)
  .catch(e => sair({ ok: false, erro: `não consegui abrir o navegador com o perfil do PANDORA (feche a janela de login, se estiver aberta): ${String(e).slice(0, 200)}` }, 7));
const pag = ctx.pages()[0] || await ctx.newPage();
const fechar = async (o, cod) => { await ctx.close().catch(() => {}); sair(o, cod); };
await pag.goto(job.site, { waitUntil: "domcontentloaded", timeout: 120000 });

// sinal de sessão em cada site. O ChatGPT de hoje (12/2026) tem a caixa de prompt como contenteditable e a mostra
// até DESLOGADO: o que distingue a sessão é NÃO haver botão "Log in"/"Sign up". O Flow: o botão de projeto novo.
const caixa_prompt = job.provedor === "chatgpt" ? pag.locator("#prompt-textarea, [contenteditable=true]").first()
  : pag.locator("button, a, div[role=button]").filter({ hasText: /novo projeto|new project/i }).first();
const sem_login = job.provedor === "chatgpt" ? pag.locator("button, a").filter({ hasText: /^log ?in$|^sign ?up$|^entrar$/i }).first() : null;
const sessao_ok = async () => {
  if (!(await caixa_prompt.count())) return false;
  return !sem_login || !(await sem_login.count());
};
const semLogin = async () => {  // onde a página parou: é o que a tela mostra quando o login não pegou
  if (avisou_robo.sim)  // o desafio ficou na frente: a solução é na JANELA ABERTA, não em entrar de novo
    return `${NOME} pediu verificação de robô ("Just a moment…"): na janela que o PANDORA abriu, resolva o desafio (clique na caixa). ` +
      `Depois clique em Conferir login de novo: a conferência agora espera até 4 min e fecha sozinha quando a página passar.`;
  const u = new URL(pag.url());
  return `${NOME} sem login neste perfil: a página parou em ${u.host}${u.pathname} ("${(await pag.title().catch(() => "")).slice(0, 80)}"). ` +
    `Em Conexões, clique em "Entrar no ${NOME}" e entre na janela que o PANDORA abrir`;
};
// o desafio de robô ("Just a moment…" do Cloudflare, caixa de verificação…) aparece na JANELA ABERTA: nunca contorna —
// quem está na frente da janela resolve, e a conferência/generação continuam quando a página passa (a mesma regra do projeto)
const robo = async () => /captcha|unusual activity|verify you are human|não sou um robô|just a moment/i.test(await pag.content());
const avisou_robo = { sim: false };

if (job.conferir) {
  // conferir: até 4 min — o desafio do site se resolve na janela aberta, por quem está na frente dela
  const fim = Date.now() + 240000;
  let ok = false;
  for (; Date.now() < fim && !ok;) {
    ok = await sessao_ok();
    if (!ok && await robo()) avisou_robo.sim = true;  // segue esperando: a solução é na janela, à mão
    if (!ok) await pag.waitForTimeout(3000);
  }
  await fechar(ok ? { ok: true, logado: true } : { ok: false, erro: await semLogin() }, ok ? 0 : 3);
}
if (!job.conferir && !(await sessao_ok().catch(() => false)))
  await fechar({ ok: false, erro: await semLogin() }, 3);
const espera = (job.espera_s || 240) * 1000;
const anexar = async () => {  // imagens de referência pelo campo de arquivo da página; sem campo, falha (nunca gera sem ela)
  if (!(job.referencia || []).length) return;
  const campo = pag.locator("input[type=file]").first();
  if (!await campo.count()) {  // o campo só aparece depois do botão de anexar/adicionar imagem
    const botao = pag.getByRole("button", { name: /anexar|adicionar|add|upload|imagem|image|ingrediente|ingredient/i }).first();
    if (await botao.count()) { await botao.click(); await campo.waitFor({ state: "attached", timeout: 15000 }).catch(() => {}); }
  }
  if (!await campo.count()) await fechar({ ok: false, erro: "não achei onde anexar a imagem de referência nesta página" }, 6);
  await campo.setInputFiles(job.referencia);
  await pag.waitForTimeout(6000);  // envio da imagem antes do pedido
};
const grandes = () => pag.evaluate(() => [...document.images].filter(i => i.naturalWidth >= 700 && i.complete).map(i => i.src));

try {
  const antes = new Set(await grandes());
  let caixa = caixa_prompt;
  if (job.provedor === "flow") {
    await caixa_prompt.click();
    caixa = pag.locator("textarea, div[contenteditable=true]").first();
    await caixa.waitFor({ timeout: 60000 });
  }
  await anexar();
  await caixa.click();
  await pag.keyboard.type(job.provedor === "chatgpt"
    ? `Gere uma imagem ${job.retrato ? "vertical 9:16" : "horizontal 16:9"} com este prompt, sem alterar nada e sem texto na imagem: ${job.prompt}`
    : job.prompt + (job.retrato ? " (vertical 9:16)" : ""));
  await pag.keyboard.press("Enter");
  let src = null;
  for (const fim = Date.now() + espera; Date.now() < fim && !src;) {
    await pag.waitForTimeout(3000);
    if (await robo()) await fechar({ ok: false, erro: "verificação de robô na página: resolva você mesmo na janela e tente de novo" }, 4);
    src = (await grandes()).find(s => !antes.has(s)) || null;
  }
  if (!src) await fechar({ ok: false, erro: `nenhuma imagem nova em ${espera / 1000} s` }, 5);
  await pag.waitForTimeout(2500);  // a imagem final substitui a prévia em alguns sites
  src = (await grandes()).find(s => !antes.has(s)) || src;
  const b64 = await pag.evaluate(async s => {  // baixa de dentro da página (mesmos cookies da sessão)
    const r = await fetch(s); const buf = new Uint8Array(await r.arrayBuffer());
    let bin = ""; for (let i = 0; i < buf.length; i += 32768) bin += String.fromCharCode(...buf.subarray(i, i + 32768));
    return btoa(bin);
  }, src);
  fs.writeFileSync(job.destino, Buffer.from(b64, "base64"));
  await fechar({ ok: true, arquivo: job.destino });
} catch (e) {
  await fechar({ ok: false, erro: String(e).slice(0, 300) }, 1);
}
