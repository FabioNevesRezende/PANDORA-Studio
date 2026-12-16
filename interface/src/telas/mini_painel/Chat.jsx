// PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
// SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
import { useCallback, useEffect, useRef, useState } from "react";
import { Bot, Download, LoaderCircle, Send, Square, UserRound, X } from "lucide-react";
import { api } from "../../api.js";
import { useAvisar } from "../../casco/avisos.jsx";

const ESTADO = { trabalhando: "a IA está trabalhando", esperando: "esperando você", pronto: "vídeo pronto" };
const DE = { voce: "Você", ia: "IA", pandora: "PANDORA" };

// a conversa com a IA dos Shorts: ela roda escondida e aqui aparece só o que foi dito dos dois lados
export function Chat({ id, nomeDe, aoFechar, aoMudar }) {
  const avisar = useAvisar();
  const [c, setC] = useState(null);
  const [texto, setTexto] = useState("");
  const [enviando, setEnviando] = useState(false);
  const [falha, setFalha] = useState("");
  const fim = useRef(null);
  const atual = useRef(id);  // a resposta que chega atrasada, de outra conversa, fica de fora
  atual.current = id;
  const base = `/api/mini-painel/conversa/${encodeURIComponent(id)}`;
  const ler = useCallback(() => api(base)
    .then(r => { if (r.id === atual.current) { setC(r); setFalha(""); } })
    .catch(e => { if (id === atual.current) setFalha(e.message); }), [base, id]);
  const trabalhando = !!c && c.estado === "trabalhando";
  useEffect(() => { setC(null); setFalha(""); ler(); }, [ler]);
  useEffect(() => {  // leitura que falhou: continua tentando, mais devagar, com o aviso na tela (sem repetir alerta)
    const t = setInterval(ler, falha ? 15000 : trabalhando ? 2500 : 10000);
    return () => clearInterval(t);
  }, [ler, trabalhando, falha]);
  const n = c ? c.mensagens.length : 0;
  useEffect(() => { if (fim.current) fim.current.scrollIntoView({ block: "nearest" }); }, [n]);

  async function enviar(ev) {
    ev.preventDefault();
    if (!texto.trim()) return;
    setEnviando(true);
    try {
      await api(`${base}/mensagem`, { texto: texto.trim() });
      setTexto("");
      await ler();
      aoMudar();
    } catch (e) {
      avisar(e.message, "erro");
    }
    setEnviando(false);
  }
  const parar = () => api(`${base}/parar`, {}).then(ler).then(aoMudar).catch(e => avisar(e.message, "erro"));

  return (
    <section className="cartao mp-chat" aria-labelledby="mp-chat-titulo" data-fn="mp_chat">
      <div className="cartao-cab">
        <h2 id="mp-chat-titulo" className="titulo-secao"><Bot className="ico" />{c ? nomeDe(c.motor) : "Conversa"}</h2>
        {c && <span className={c.estado === "pronto" ? "selo selo-ok" : "selo"}>{ESTADO[c.estado]}</span>}
        <div className="mp-chat-acoes">
          {trabalhando && <button type="button" className="bt bt-pequeno bt-fantasma" onClick={parar} data-fn="mp_chat_parar"><Square className="ico ico-p" />Parar a IA</button>}
          <button type="button" className="bt bt-pequeno bt-fantasma bt-icone" onClick={aoFechar} aria-label="Fechar a conversa"><X className="ico ico-p" /></button>
        </div>
      </div>
      {falha && (
        <p className="texto-p" role="alert">Não consegui ler a conversa: {falha}{" "}
          <button type="button" className="bt bt-pequeno" onClick={() => { setFalha(""); ler(); }}>Tentar de novo</button>
        </p>
      )}
      {!c && !falha && <p className="texto-p" role="status">Abrindo a conversa…</p>}
      {c && (
        <ol className="mp-mensagens" aria-live="polite">
          {c.mensagens.map((m, i) => (
            <li key={i} className={`mp-msg mp-msg-${m.de}`}>
              <span className="mp-msg-quem">{m.de === "voce" ? <UserRound className="ico ico-p" /> : <Bot className="ico ico-p" />}{DE[m.de]}</span>
              {m.texto && <p className="mp-msg-texto">{m.texto}</p>}
              {m.imagens && m.imagens.length > 0 && (
                <div className="mp-imagens">
                  {m.imagens.map(rel => {
                    const src = `${base}/imagem?caminho=${encodeURIComponent(rel)}`;
                    return <a key={rel} href={src} target="_blank" rel="noreferrer" title="Abrir a imagem inteira"><img src={src} alt={`Imagem que a IA mostrou: ${rel.split("/").pop()}`} loading="lazy" /></a>;
                  })}
                </div>
              )}
            </li>
          ))}
          {trabalhando && (
            <li className="mp-msg mp-msg-pandora" role="status">
              <p className="mp-msg-texto"><LoaderCircle className="ico ico-p mp-gira" />A IA está {c.atividade || "trabalhando"}… pode levar alguns minutos.</p>
            </li>
          )}
          <li ref={fim} aria-hidden="true" />
        </ol>
      )}
      {c && c.video && (
        <div className="mp-video-pronto">
          <video className="mp-video" src={`${base}/video`} controls preload="metadata" aria-label="O vídeo pronto" />
          <a className="bt bt-pequeno" href={`${base}/video?baixar=1`} download><Download className="ico ico-p" />Baixar o vídeo</a>
        </div>
      )}
      {c && (
        <form className="mp-enviar" onSubmit={enviar}>
          <label className="rotulo" htmlFor="mp-resposta">Sua mensagem</label>
          <textarea id="mp-resposta" className="campo" rows={2} maxLength={4000} value={texto} disabled={trabalhando || enviando}
            placeholder={trabalhando ? "Espere a IA terminar esta parte." : "Responda a IA ou peça uma mudança."}
            onChange={ev => setTexto(ev.target.value)}
            onKeyDown={ev => { if (ev.key === "Enter" && !ev.shiftKey) enviar(ev); }} />
          <button type="submit" className="bt bt-principal" disabled={trabalhando || enviando || !texto.trim()}><Send className="ico" />{enviando ? "Enviando…" : "Enviar"}</button>
        </form>
      )}
    </section>
  );
}
