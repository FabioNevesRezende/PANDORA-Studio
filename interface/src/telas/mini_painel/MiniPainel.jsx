// PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
// SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
import { useCallback, useEffect, useState } from "react";
import { motion, useReducedMotionConfig } from "motion/react";
import { AlertTriangle, Blocks, Bot, Drama, FileArchive, MessagesSquare, Sparkles, UserRound } from "lucide-react";
import { api } from "../../api.js";
import { useAvisar } from "../../casco/avisos.jsx";
import { hrefDe } from "../../rota.js";
import Abas from "../bibliotecas/Abas.jsx";
import { Topo } from "../fila/Topo.jsx";
import { Chat } from "./Chat.jsx";
import { Estilos, Miniatura } from "./Estilos.jsx";
import "../../estilo/fila.css";
import "../../estilo/mini_painel.css";

const SUB = "Vídeos verticais 9:16 feitos pela sua própria IA, seguindo um dos 3 motores do PANDORA ou um estilo que você importou.";
const FAIXA = "faz Shorts conversando com a sua IA dos Shorts (Claude Code, Codex, Antigravity ou OpenCode, no seu plano). Você escolhe o motor, conta a ideia e responde o que ela perguntar; ela trabalha escondida no seu PC e o vídeo aparece na conversa.";
const ICONES = { "apresentador-mundo-real": UserRound, "historia-chibi": Drama, "mundo-de-blocos": Blocks };
const ABAS = [{ id: "motores", nome: "Motores", ico: Blocks }, { id: "estilos", nome: "Estilos", ico: FileArchive }];

function SuaIa({ d }) {
  const ia = d.ias.find(x => x.id === d.ia);
  const trocar = <a className="bt bt-pequeno bt-fantasma" href={hrefDe("/conexoes/shorts")}><Bot className="ico ico-p" />{ia ? "Trocar a IA" : "Escolher a IA dos Shorts"}</a>;
  if (!ia)
    return (
      <section className="cartao mp-ia mp-ia-falta" aria-labelledby="mp-ia" data-fn="mp_ia_dos_shorts">
        <h2 id="mp-ia" className="titulo-secao"><AlertTriangle className="ico" />Falta escolher a sua IA dos Shorts</h2>
        <p className="texto-p">Os motores são seguidos por uma IA programadora sua, instalada neste PC e usada pelo seu plano: <span data-fn="mini_ia_opencode">Claude Code, Codex, Antigravity ou OpenCode.</span> Sem ela os motores não começam.</p>
        {trocar}
      </section>
    );
  return (
    <section className={ia.instalada ? "cartao mp-ia" : "cartao mp-ia mp-ia-falta"} aria-labelledby="mp-ia" data-fn="mp_ia_dos_shorts">
      <h2 id="mp-ia" className="titulo-secao"><Bot className="ico" />Sua IA dos Shorts: {ia.nome}</h2>
      <p className="texto-p">{ia.instalada ? "Ela roda escondida, começando na pasta do motor, e cada vídeo gasta um pedaço da cota do seu plano. Você vê aqui só a conversa." : ia.motivo}</p>
      {trocar}
    </section>
  );
}

// /mini-painel: os Shorts dos 3 motores fixos da versão grátis e dos estilos que a pessoa importou (1.2.1), feitos pela IA
// programadora da própria pessoa (16/12/2026)
export default function MiniPainel() {
  const avisar = useAvisar();
  const reduzir = useReducedMotionConfig();
  const [d, setD] = useState(null);
  const [erro, setErro] = useState("");
  const [aberta, setAberta] = useState(null);
  const [ideias, setIdeias] = useState({});
  const [criando, setCriando] = useState("");
  const [aba, setAba] = useState("motores");
  const ler = useCallback(() => api("/api/mini-painel").then(r => { setD(r); setErro(""); }).catch(e => setErro(e.message)), []);
  useEffect(() => {
    ler();
    const t = setInterval(ler, 8000);
    return () => clearInterval(t);
  }, [ler]);
  const ia = d && d.ias.find(x => x.id === d.ia);
  const pronta = !!(ia && ia.instalada);
  const opcoes = d ? [...d.motores, ...d.estilos.filter(e => e.estado === "pronto")] : [];  // o estilo entra com o quadro de teste pronto
  const nomeDe = id => ((d && [...d.motores, ...d.estilos].find(m => m.id === id)) || {}).nome || id;

  async function comecar(motor) {
    setCriando(motor);
    try {
      const r = await api("/api/mini-painel/conversa", { motor, ideia: (ideias[motor] || "").trim() });
      setIdeias(x => ({ ...x, [motor]: "" }));
      setAberta(r.id);
      ler();
    } catch (e) {
      avisar(e.message, "erro");
    }
    setCriando("");
  }

  const entra = reduzir ? {} : { initial: { opacity: 0, y: 8 }, animate: { opacity: 1, y: 0 } };
  return (
    <div className="conteudo fl-tela mp-tela" data-fn="mp_mini_painel">
      <Topo titulo="Mini Painel de Shorts" selo={<span className="selo">9:16</span>} sub={SUB} faixa={FAIXA} />

      <aside className="cartao mp-dica" aria-labelledby="mp-dica" data-fn="mp_dica_criador">
        <h2 id="mp-dica" className="titulo-secao"><Sparkles className="ico" />De criador para criador</h2>
        <p className="texto-p">Os motores fazem exatamente o que você pedir. Quanto melhor a sua descrição e o seu pedido, melhor fica o vídeo.
          O limite é o jeito como você quer dirigir a IA; o resto, a IA faz.</p>
      </aside>

      {erro && <p className="texto-p" role="alert">Não deu para ler o Mini Painel: {erro}</p>}
      {!d && !erro && <p className="texto-p" role="status">Carregando…</p>}
      {d && <SuaIa d={d} />}

      {aberta && <Chat id={aberta} nomeDe={nomeDe} aoFechar={() => setAberta(null)} aoMudar={ler} />}

      {d && <Abas grupo="mp-aba" rotulo="Motores e estilos" abas={ABAS} atual={aba} aoTrocar={setAba} />}
      {d && aba === "estilos" && <Estilos estilos={d.estilos} pronta={pronta} aoMudar={ler}
        ocupada={d.estilos.some(e => e.estado === "testando") || d.conversas.some(c => c.trabalhando)} />}

      {d && aba === "motores" && (
        <div className="mp-grade" data-fn="mp_motores">
          {opcoes.map((m, i) => {
            const Ico = ICONES[m.id] || Sparkles;
            return (
              <motion.section key={m.id} {...entra} transition={reduzir ? undefined : { delay: 0.05 * i }} className="cartao mp-motor" aria-labelledby={`mp-m-${m.id}`}>
                <h2 id={`mp-m-${m.id}`} className="titulo-secao"><Ico className="ico" />{m.nome}</h2>
                {m.miniatura > 0 && <Miniatura e={m} />}
                <p className="texto-p">{m.texto}</p>
                <p className="texto-p mp-precisa"><strong>Precisa de:</strong> {m.precisa}</p>
                <label className="rotulo" htmlFor={`mp-ideia-${m.id}`}>A ideia (opcional)</label>
                <textarea id={`mp-ideia-${m.id}`} className="campo" rows={3} maxLength={2000} value={ideias[m.id] || ""} disabled={!!criando}
                  placeholder="Conte o que você quer. Em branco, a IA pergunta." onChange={ev => setIdeias(x => ({ ...x, [m.id]: ev.target.value }))} />
                <button type="button" className="bt bt-principal" onClick={() => comecar(m.id)} disabled={!pronta || !!criando}
                  title={pronta ? undefined : "Escolha a sua IA dos Shorts primeiro"}>
                  <MessagesSquare className="ico" />{criando === m.id ? "Abrindo a conversa…" : "Conversar com a IA"}
                </button>
              </motion.section>
            );
          })}
        </div>
      )}

      {d && (
        <section className="cartao" aria-labelledby="mp-conversas" data-fn="mp_conversas">
          <div className="cartao-cab"><h2 id="mp-conversas" className="titulo-secao">Suas conversas</h2></div>
          {d.conversas.length ? (
            <ul className="mp-lista">
              {d.conversas.map(c => (
                <li key={c.id}>
                  <button type="button" className={c.id === aberta ? "mp-conversa ativo" : "mp-conversa"} onClick={() => setAberta(c.id)} aria-current={c.id === aberta || undefined}>
                    <strong>{nomeDe(c.motor)}</strong>
                    <span className="texto-p">{c.criada} · {c.trabalhando ? "a IA está trabalhando" : c.video ? "vídeo pronto" : "esperando você"}</span>
                    <span className="texto-p mp-primeira">{c.primeira}</span>
                  </button>
                </li>
              ))}
            </ul>
          ) : <p className="texto-p">Nenhuma ainda. A primeira aparece aqui assim que você começar.</p>}
        </section>
      )}
    </div>
  );
}
