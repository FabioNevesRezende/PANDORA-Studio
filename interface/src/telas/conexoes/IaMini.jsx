// PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
// SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
import { useCallback, useEffect, useState } from "react";
import { motion } from "motion/react";
import { Bot, CheckCircle2, Info, TriangleAlert } from "lucide-react";
import { api } from "../../api.js";
import { useAvisar } from "../../casco/avisos.jsx";
import { hrefDe } from "../../rota.js";
import { salvar } from "./dados.js";
import "../../estilo/conexoes-cerebros.css";

// /conexoes/shorts: qual IA programadora da pessoa segue os motores do Mini Painel (pedido de 16/12/2026)
export default function IaMini() {
  const avisar = useAvisar();
  const [d, setD] = useState(null);
  const [gravando, setGravando] = useState("");
  const [falha, setFalha] = useState("");
  const ler = useCallback(() => api("/api/mini-painel").then(r => { setD(r); setFalha(""); }).catch(e => setFalha(e.message)), []);
  useEffect(() => { ler(); }, [ler]);

  async function escolher(id) {
    setGravando(id);
    try {
      await salvar({ ia_shorts: id });
      await ler();
      avisar(id ? "IA dos Shorts guardada." : "IA dos Shorts desligada.", "ok");
    } catch (e) {
      avisar(e.message, "erro");
    }
    setGravando("");
  }

  return (
    <div className="cb-tela">
      <header className="topo-tela">
        <div>
          <span className="rotulo cb-rotulo">Ajustes · Conexões</span>
          <h1 className="titulo-cursivo">IA dos Shorts</h1>
          <p className="subtitulo">A IA programadora sua que segue os motores do Mini Painel de Shorts.</p>
        </div>
      </header>

      <nav className="abas aba-desliza cb-abas" aria-label="Conexões">
        <a href={hrefDe("/conexoes")} className="aba">Conexões e APIs</a>
        <a href={hrefDe("/conexoes/cerebros")} className="aba">IAs conectadas</a>
        <a href={hrefDe("/conexoes/shorts")} className="aba ativo" aria-current="page">
          IA dos Shorts
          <motion.span layoutId="cb-aba-risco" className="aba-risco" />
        </a>
      </nav>

      <div className="cb-faixa">
        <Info className="ico" aria-hidden="true" />
        <p><strong>Como funciona:</strong> os motores do Mini Painel são manuais para uma IA programadora. A que você escolher aqui
          (instalada neste PC e usada pelo seu próprio plano) roda escondida, começando na pasta do motor, e o manual do motor manda ela
          trabalhar só ali. Para trabalhar sozinha, ela roda comandos e cria arquivos no seu PC sem pedir licença a cada passo: escolha
          uma IA em que você confia. Ela instala o que o motor precisa na primeira vez e conversa com você pelo chat do Mini Painel.
          Cada vídeo gasta um pedaço da cota do seu plano; se a cota acabar, ela avisa na conversa.</p>
      </div>

      {falha && (
        <p className="texto-p" role="alert">Não consegui procurar as IAs instaladas: {falha}{" "}
          <button type="button" className="bt bt-pequeno" onClick={ler}>Tentar de novo</button>
        </p>
      )}
      {!d && !falha && <p className="texto-p" role="status">Procurando as IAs instaladas…</p>}
      {d && (
        <fieldset className="cartao" data-fn="cx_ia_shorts">
          <legend className="titulo-secao">Escolha a sua IA dos Shorts</legend>
          {d.ias.map(ia => (
            <label key={ia.id} className="cb-linha">
              <input type="radio" name="ia_shorts" value={ia.id} checked={d.ia === ia.id} disabled={!!gravando} onChange={() => escolher(ia.id)} />
              <Bot className="ico ico-p" aria-hidden="true" /><strong>{ia.nome}</strong>
              {ia.instalada
                ? <span className="texto-p"><CheckCircle2 className="ico ico-p" aria-hidden="true" /> instalada neste PC</span>
                : <span className="texto-p"><TriangleAlert className="ico ico-p" aria-hidden="true" /> {ia.motivo}</span>}
            </label>
          ))}
          {d.ia && <button type="button" className="bt bt-pequeno bt-fantasma" onClick={() => escolher("")} disabled={!!gravando}>Não usar nenhuma</button>}
          <p className="texto-p">Antes, entre na sua conta pela própria IA (uma vez, no terminal ou no aplicativo dela). O PANDORA nunca pede a sua senha.</p>
        </fieldset>
      )}
      <a className="bt bt-pequeno" href={hrefDe("/mini-painel")}>Ir para o Mini Painel de Shorts</a>
    </div>
  );
}
