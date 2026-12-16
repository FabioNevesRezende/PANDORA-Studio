// PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
// SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
import { useRef, useState } from "react";
import { AlertTriangle, FileArchive, ImageOff, LoaderCircle, RotateCcw, Square, Trash2, Upload } from "lucide-react";
import { api, enviarArquivo } from "../../api.js";
import { useAvisar } from "../../casco/avisos.jsx";

const SEM_IA = "Escolha a sua IA dos Shorts (Conexões › IA dos Shorts) para importar e testar estilos.";
const OCUPADA = "A sua IA dos Shorts está trabalhando numa conversa ou no teste de um estilo. Quando ela terminar, você importa ou testa outro.";
const ESTADO = { novo: "o teste não começou", testando: "a IA está fazendo o quadro de teste", pronto: "pronto para usar", falhou: "o teste não passou" };

export function Miniatura({ e }) {
  if (e.miniatura)
    return <img className="mp-miniatura" src={`/api/mini-painel/estilo/${encodeURIComponent(e.id)}/miniatura?v=${e.miniatura}`} alt={`Quadro de teste do estilo ${e.nome}`} loading="lazy" />;
  return <div className="mp-miniatura mp-sem-quadro" aria-hidden="true">{e.estado === "testando" ? <LoaderCircle className="ico mp-gira" /> : <ImageOff className="ico" />}</div>;
}

// aba Estilos do Mini Painel (1.2.1): a pessoa importa a pasta de uma skill zipada e a IA dos Shorts dela faz 1 quadro de
// teste; com o quadro pronto o estilo entra na aba Motores. Fica só na pasta de dados dela, nunca no código.
export function Estilos({ estilos, pronta, ocupada, aoMudar }) {
  const avisar = useAvisar();
  const arquivo = useRef(null);
  const [enviando, setEnviando] = useState(false);
  const [fazendo, setFazendo] = useState("");  // o estilo que está sendo tirado ou parado (a varredura leva uns segundos)
  const porque = !pronta ? SEM_IA : ocupada ? OCUPADA : "";

  async function importar(ev) {
    const f = ev.target.files && ev.target.files[0];
    ev.target.value = "";
    if (!f) return;
    setEnviando(true);
    try {
      const r = await enviarArquivo("/api/mini-painel/estilos/importar", f);
      avisar(r.aviso || "Estilo importado. A sua IA está fazendo o quadro de teste.", r.aviso ? "erro" : "");
      aoMudar();
    } catch (e) {
      avisar(e.message, "erro");
    }
    setEnviando(false);
  }
  const acao = (e, oQue) => {
    setFazendo(e.id);
    api(`/api/mini-painel/estilo/${encodeURIComponent(e.id)}/${oQue}`, {}).then(aoMudar).catch(x => avisar(x.message, "erro")).finally(() => setFazendo(""));
  };
  const tirar = e => { if (window.confirm(`Tirar o estilo "${e.nome}" do PANDORA? A pasta dele é apagada daqui; o seu ZIP continua com você.`)) acao(e, "tirar"); };

  return (
    <>
      <section className="cartao mp-guia" aria-labelledby="mp-guia" data-fn="mp_importar_estilo">
        <h2 id="mp-guia" className="titulo-secao"><FileArchive className="ico" />Importar estilo</h2>
        <p className="texto-p">Use a skill que você já tem: a pasta com o arquivo SKILL.md. Ela vira um estilo só do Mini Painel de Shorts (o vídeo longo não usa).</p>
        <ol className="mp-passos texto-p">
          <li>No seu PC, ache a pasta da skill: a que tem o SKILL.md e o que ele usa (scripts, imagens, fontes). Se não sabe onde ela está, pergunte à sua IA.</li>
          <li>Zipe a pasta inteira: clique nela com o botão direito e escolha Compactar para arquivo ZIP. Se essa opção não aparecer, escolha Mostrar mais opções › Enviar para › Pasta compactada. Até 80 MB e 600 arquivos: se a pasta tiver node_modules (programas baixados) ou vídeos grandes, zipe uma cópia sem eles.</li>
          <li>Clique em Importar estilo e escolha o ZIP.</li>
          <li>A sua IA dos Shorts lê o SKILL.md e faz 1 quadro de teste. Com o quadro pronto, o estilo aparece na aba Motores e você conversa com ele como com os outros.</li>
        </ol>
        <p className="texto-p mp-aviso"><AlertTriangle className="ico ico-p" />A IA segue o que o SKILL.md mandar, inclusive rodar programas no seu PC. Importe só skill de quem você confia.</p>
        <input ref={arquivo} type="file" accept=".zip,application/zip" hidden onChange={importar} aria-label="ZIP da skill" />
        <button type="button" className="bt bt-principal" onClick={() => arquivo.current.click()} disabled={!!porque || enviando}
          title={porque || undefined}>
          <Upload className="ico" />{enviando ? "Importando…" : "Importar estilo"}
        </button>
        {porque && <p className="texto-p" role="status">{porque}</p>}
      </section>

      <section className="cartao" aria-labelledby="mp-importados" data-fn="mp_estilos_importados">
        <div className="cartao-cab"><h2 id="mp-importados" className="titulo-secao">Seus estilos</h2></div>
        {estilos.length ? (
          <ul className="mp-estilos" aria-live="polite">
            {estilos.map(e => (
              <li key={e.id} className="mp-estilo">
                <Miniatura e={e} />
                <div className="mp-estilo-texto">
                  <strong>{e.nome}</strong>
                  <span className={e.estado === "pronto" ? "selo selo-ok" : "selo"}>{ESTADO[e.estado] || e.estado}</span>
                  {e.texto && <p className="texto-p">{e.texto}</p>}
                  {e.motivo && <p className="texto-p mp-motivo">{e.motivo}</p>}
                  <div className="mp-estilo-acoes">
                    {(e.estado === "falhou" || e.estado === "novo") && (
                      <button type="button" className="bt bt-pequeno" onClick={() => acao(e, "testar")} disabled={!!porque || !!fazendo} title={porque || undefined}><RotateCcw className="ico ico-p" />Testar de novo</button>
                    )}
                    {e.estado === "testando" && (
                      <button type="button" className="bt bt-pequeno" onClick={() => acao(e, "parar")} disabled={!!fazendo}><Square className="ico ico-p" />Parar o teste</button>
                    )}
                    <button type="button" className="bt bt-pequeno bt-fantasma" onClick={() => tirar(e)} disabled={!!fazendo}><Trash2 className="ico ico-p" />{fazendo === e.id ? "Aguarde…" : "Tirar o estilo"}</button>
                  </div>
                </div>
              </li>
            ))}
          </ul>
        ) : <p className="texto-p">Nenhum ainda. O estilo que você importar aparece aqui, com o quadro de teste.</p>}
      </section>
    </>
  );
}
