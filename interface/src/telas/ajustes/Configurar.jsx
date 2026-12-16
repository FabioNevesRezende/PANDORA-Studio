// PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
// SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
import { useEffect, useRef, useState } from "react";
import { CheckCircle2, CircleDashed, ExternalLink, RotateCcw, SkipForward } from "lucide-react";
import { hrefDe } from "../../rota.js";
import { FalaDaPandora, FalaDaPessoa } from "../../casco/conversa/Mensagens.jsx";
import { remover, salvar, useConexoes } from "../conexoes/dados.js";
import { S } from "../conexoes/servicos.js";
import AvisoDaChave from "../conexoes/AvisoDaChave.jsx";
import { Login } from "../cerebro/Contas.jsx";
import { useIasDoPc } from "../cerebro/useIasDoPc.js";
import { Cab } from "./pecas.jsx";
import { contar, ehGratis, fimDaChave, gravarPulados, iasNoPc, lerPulados, paraQue, passo3, resposta, roteiro, siteDe, veredito } from "./configurar.js";

// Ajustes › Configure para mim (pedido de 16/12/2026): um chat de roteiro fixo com a Pandorinha, sem IA (quem configura pode
// ainda não ter nenhuma). A chave vai só no POST de /api/config, como na janela de Conexões; a conversa guarda só o fim dela.
const Pandora = ({ children, ...resto }) => <FalaDaPandora {...resto}><div className="msg-bolha">{children}</div></FalaDaPandora>;
const nomes = l => l.map(s => s.nome).join(", ");

export default function Configurar({ config: casco }) {
  const cx = useConexoes(casco);
  const iasPc = useIasDoPc(cx.config);
  const [pulados, setPulados] = useState(lerPulados);
  const [fila, setFila] = useState(null);  // os ids a pedir, na ordem; nasce no Começar e cresce se a pessoa quiser as pagas
  const [pagas, setPagas] = useState(null);  // null: ainda não perguntei; "sim" / "nao"
  const [feitos, setFeitos] = useState([]);  // { id, como, fim, msg }: nunca a chave inteira

  if (cx.erro && !cx.config) return (
    <>
      <Cab id="aj-t-configurar" titulo="Configure para mim" desc="Um chat com a Pandora que deixa o PANDORA pronto." />
      <div className="cartao aj-erro" role="alert">
        <p>Não deu para ler os ajustes: {cx.erro}</p>
        <button type="button" className="bt bt-pequeno" onClick={cx.carregar}>Tentar de novo</button>
      </div>
    </>
  );
  if (!cx.config) return <p className="texto-p" role="status">Carregando…</p>;

  const r = roteiro(cx.config, pulados);
  const ias = iasNoPc(cx.config, iasPc);
  const naFila = id => !!fila && fila.includes(id);
  const atual = fila && fila.find(id => !feitos.some(f => f.id === id));
  const pagasFaltam = r.faltam.filter(s => !ehGratis(s) && !naFila(s.id));
  const gratisFaltam = r.faltam.filter(ehGratis);
  const anotar = (id, como, fim = "", msg = "") => setFeitos(x => [...x, { id, como, fim, msg }]);
  const pular = (id, como = "pulei", fim = "") => {
    const p = [...pulados, id];
    setPulados(p);
    gravarPulados(p);
    anotar(id, como, fim);
  };
  const recomecar = () => {
    setPulados([]);
    gravarPulados([]);
    setFeitos([]);
    setFila(null);
    setPagas(null);
  };
  const pagasTotal = r.faltam.length - gratisFaltam.length;
  const faltam = [gratisFaltam.length && contar(gratisFaltam.length, "de chave grátis", "de chave grátis"),
    pagasTotal && contar(pagasTotal, "paga ou por assinatura", "pagas ou por assinatura")].filter(Boolean).join(" e ");

  return (
    <>
      <Cab id="aj-t-configurar" titulo="Configure para mim" desc="Um chat com a Pandora que deixa o PANDORA pronto: as IAs do seu PC e as chaves de API, uma por uma." />
      {cx.erro && (
        <p className="texto-p aj-cf-erro" role="alert">Não deu para reler os ajustes: {cx.erro}{" "}
          <button type="button" className="bt bt-pequeno" onClick={cx.carregar}>Tentar de novo</button></p>
      )}
      <div className="aj-cf" role="log" aria-live="polite">
        <Pandora>
          <p>Oi! Vou deixar o PANDORA pronto com você, um passo de cada vez. Cada chave fica guardada só neste computador, no arquivo de configuração do PANDORA, e só vai para o próprio site dela, para usar e para testar.</p>
        </Pandora>
        <Pandora data-fn="aj_configure_ias">
          <p><strong>IAs que achei neste PC</strong> (elas usam o seu próprio plano, sem chave):</p>
          <ul className="aj-cf-ias">
            {ias.map(ia => (
              <li key={ia.id} className={ia.tem ? "tem" : ""}>
                {ia.tem ? <CheckCircle2 className="ico ico-p" aria-hidden="true" /> : <CircleDashed className="ico ico-p" aria-hidden="true" />}
                <span>
                  <strong>{ia.nome}</strong>: {ia.tem ? ia.faz : ia.curto || "não achei"}{ia.plano && <> · <span>{ia.plano}</span></>}
                  {ia.tem && <Login k={ia.id} />}
                  {ia.aviso && <details className="aj-cf-como"><summary>Como resolver</summary><p>{ia.aviso}</p></details>}
                </span>
              </li>
            ))}
          </ul>
          {ias.some(ia => ia.tem)
            ? <p>Achar o programa não quer dizer que você está com a conta aberta nele: o Verificar login, ao lado de cada uma, confere isso. Para escolher qual faz cada coisa: <a href={hrefDe("/inteligencia")}>IA de texto</a> e <a href={hrefDe("/conexoes/shorts")}>IA dos Shorts</a>.</p>
            : <p>Não achei nenhuma, e o roteiro precisa de uma IA. Instale o Claude Code, o Codex, o Antigravity ou o OpenCode e entre na sua conta; ou conecte aqui embaixo a chave da OpenAI ou do OpenRouter (pagas, vêm depois das grátis); ou use um modelo local em <a href={hrefDe("/inteligencia")}>IA de texto</a>.</p>}
        </Pandora>
        <Pandora data-fn="aj_configure_chaves">
          <p>Agora as chaves de API.{r.ja.some(s => !naFila(s.id)) ? ` Já estão conectadas: ${nomes(r.ja.filter(s => !naFila(s.id)))}.` : ""}</p>
          {fila === null && (r.faltam.length
            ? <><p>Faltam {faltam}{r.pulados.length ? `, fora ${r.pulados.length} que você pulou antes` : ""}. Vou pedir uma por uma, com o site e o link de criar a chave, começando pelas grátis; as pagas só se você quiser. Se não quiser alguma, é só clicar em Pular chave API.</p>
                <div className="fila"><button type="button" className="bt bt-principal bt-pequeno" onClick={() => setFila(gratisFaltam.map(s => s.id))}>Começar</button></div></>
            : <p>Não falta nenhuma{r.pulados.length ? ` (você pulou: ${nomes(r.pulados)})` : ""}.</p>)}
        </Pandora>
        {feitos.map(f => (
          <div key={f.id} className="aj-cf-feito">
            <Pandora><p><strong>{S[f.id].nome}</strong></p></Pandora>
            <FalaDaPessoa>{f.fim ? `Chave colada: ${f.fim}` : "Pular chave API"}</FalaDaPessoa>
            <Pandora><p>{resposta(f)}</p></Pandora>
          </div>
        ))}
        {atual && <Pedido key={atual} s={S[atual]} cx={cx} anotar={anotar} pular={pular} />}
        {fila && !atual && pagas === null && pagasFaltam.length > 0 && (
          <Pandora>
            <p>{fila.length ? "As grátis acabaram. " : ""}Faltam {contar(pagasFaltam.length, "paga ou por assinatura", "pagas ou por assinatura")}: {nomes(pagasFaltam)}. Cada uma cobra na sua conta do próprio site. Quer conectar alguma?</p>
            <div className="fila">
              <button type="button" className="bt bt-pequeno" data-fn="aj_configure_pagas" onClick={() => { setPagas("sim"); setFila([...fila, ...pagasFaltam.map(s => s.id)]); }}>Sim, seguir com as pagas</button>
              <button type="button" className="bt bt-fantasma bt-pequeno" onClick={() => setPagas("nao")}>Não, terminar aqui</button>
            </div>
          </Pandora>
        )}
        {fila && !atual && (pagas !== null || !pagasFaltam.length) && <Pronto feitos={feitos} />}
        {(r.pulados.length > 0 || feitos.length > 0) && (
          <div className="fila aj-cf-recomecar">
            <button type="button" className="bt bt-fantasma bt-pequeno" onClick={recomecar} data-fn="aj_configure_recomecar">
              <RotateCcw className="ico ico-p" aria-hidden="true" />{pulados.length ? "Recomeçar e pedir de novo as que pulei" : "Recomeçar a conversa"}
            </button>
          </div>
        )}
      </div>
    </>
  );
}

function Pronto({ feitos }) {
  const titulo = useRef(null);
  useEffect(() => { if (titulo.current) titulo.current.focus(); }, []);
  const lista = (texto, comos) => {
    const l = feitos.filter(f => comos.includes(f.como));
    return l.length ? <p>{texto}: {l.map(f => S[f.id].nome).join(", ")}.</p> : null;
  };
  return (
    <Pandora>
      <p ref={titulo} tabIndex={-1}><strong>Pronto!</strong></p>
      {lista("Conectei agora", ["ok", "guardada"])}
      {lista("Ficaram guardadas, mas o teste não passou", ["falhou"])}
      {lista("Ficaram para depois", ["pulei", "apagou"])}
      <p>Para conectar depois as que ficaram, volte aqui em Ajustes, Configure para mim. As chaves guardadas não se perdem.</p>
      <div className="fila">
        <a className="bt bt-principal bt-pequeno" href={hrefDe("/novo/longo")}>Criar um vídeo</a>
        <a className="bt bt-pequeno" href={hrefDe("/conexoes")}>Ver em Conexões e APIs</a>
      </div>
    </Pandora>
  );
}

// o passo de uma chave: o que é, o site, o link de criar, o campo e o "Pular chave API"
function Pedido({ s, cx, anotar, pular }) {
  const [chave, setChave] = useState("");
  const [aceito, setAceito] = useState(!s.aviso);
  const [erro, setErro] = useState("");
  const [ocupado, setOcupado] = useState(false);
  const [falha, setFalha] = useState(null);  // { fim, msg }: o teste não passou; a pessoa cola outra, segue com ela ou apaga
  const caixa = useRef(null);
  const campo = useRef(null);
  // "Recomeçar" ou outra seção no meio de um teste desmontam o passo: o que terminar depois não entra mais na conversa
  const vivo = useRef(true);
  useEffect(() => {
    vivo.current = true;
    if (caixa.current) caixa.current.scrollIntoView({ block: "nearest" });
    return () => { vivo.current = false; };
  }, []);
  // o campo fica desligado enquanto guarda e testa: o foco volta para ele quando termina
  useEffect(() => { if (!ocupado && campo.current) campo.current.focus({ preventScroll: true }); }, [ocupado]);

  const enviar = async ev => {
    ev.preventDefault();
    const k = chave.trim();
    if (!k) { setErro(falha ? "Cole a chave nova, ou escolha Seguir com ela ou Apagar e pular." : "Cole a chave antes, ou clique em Pular chave API."); return; }
    if (!aceito) { setErro("Marque que entendeu a cobrança antes de guardar."); return; }
    setOcupado(true);
    setErro("");
    try {
      await salvar({ [s.chave]: k });
    } catch (e) {
      setErro("Não deu para guardar: " + (e.message || e));
      setOcupado(false);
      return;
    }
    setChave("");
    const fim = fimDaChave(k);
    const v = veredito(s.testes && s.testes.length ? await cx.testar(s) : {});
    await cx.carregar();
    if (!vivo.current) return;
    setOcupado(false);
    if (v.como === "falhou") setFalha({ fim, msg: v.msg });
    else anotar(s.id, v.como, fim);
  };

  const apagar = async () => {
    setOcupado(true);
    try {
      await remover(s.chave);
    } catch (e) {
      setErro("Não deu para apagar: " + (e.message || e));
      setOcupado(false);
      return;
    }
    await cx.carregar();
    if (vivo.current) pular(s.id, "apagou", falha.fim);
  };

  const host = new URL(siteDe(s)).host;
  return (
    <div className="aj-cf-pedido" ref={caixa}>
      <Pandora>
        <p><strong>{s.nome}</strong>: {paraQue(s)}.</p>
        <ol className="aj-cf-passos">
          <li>Abra o site: <a href={siteDe(s)} target="_blank" rel="noopener noreferrer">{host}<ExternalLink className="ico ico-p" aria-hidden="true" /></a></li>
          <li>Entre na sua conta e crie a chave: <a href={s.url} target="_blank" rel="noopener noreferrer">criar a chave de API<ExternalLink className="ico ico-p" aria-hidden="true" /></a></li>
          <li>{passo3(s)}</li>
        </ol>
        <AvisoDaChave s={s} aceito={aceito} setAceito={setAceito} />
      </Pandora>
      {falha && (
        <Pandora>
          <p>Guardei a chave ({falha.fim}), mas o teste não passou: {falha.msg || "sem resposta"}. Confira se copiou a chave inteira e cole de novo, siga com ela assim, ou apague e deixe para depois.</p>
          <div className="fila">
            <button type="button" className="bt bt-pequeno" onClick={() => anotar(s.id, "falhou", falha.fim, falha.msg)} disabled={ocupado}>Seguir com ela</button>
            <button type="button" className="bt bt-fantasma bt-pequeno" onClick={apagar} disabled={ocupado} data-fn="aj_configure_apagar">Apagar e pular</button>
          </div>
        </Pandora>
      )}
      <form className="aj-cf-campo" onSubmit={enviar}>
        <input ref={campo} className="campo" type="password" autoComplete="off" spellCheck={false} value={chave} onChange={e => setChave(e.target.value)}
          aria-label={"Chave de API do " + s.nome} placeholder="cole a chave aqui" disabled={ocupado} />
        <button type="submit" className="bt bt-principal bt-pequeno" disabled={ocupado}>{ocupado ? "Guardando e testando…" : "Guardar e testar"}</button>
        {!falha && (  // depois de um teste que falhou a chave já está guardada: cola outra, segue com ela ou apaga
          <button type="button" className="bt bt-fantasma bt-pequeno" onClick={() => pular(s.id)} disabled={ocupado}>
            <SkipForward className="ico ico-p" aria-hidden="true" />Pular chave API
          </button>
        )}
      </form>
      {erro && <p className="texto-p aj-cf-erro" role="alert">{erro}</p>}
    </div>
  );
}
