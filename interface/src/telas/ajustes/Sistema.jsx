// PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
// SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
import { CircuitBoard, Cpu, Download, ExternalLink, HardDrive, Info, MemoryStick, Mic, RefreshCw, Smartphone, TriangleAlert, AppWindow, CircleCheck, Gauge } from "lucide-react";
import { useState } from "react";
import { hrefDe, SO_NOVA } from "../../rota.js";
import { useAvisar } from "../../casco/avisos.jsx";
import { useConfig } from "../../dados.js";
import { exportarDiagnostico, gbDaPlaca, num, salvarConfig, usePerfil } from "./dados.js";
import { Breve, Cab, Chave, Entra, Opcao } from "./pecas.jsx";
import PegarLeve from "./PegarLeve.jsx";

export default function Sistema() {
  const perfil = usePerfil();
  const m = perfil.dados && perfil.dados.medida;
  const sem = perfil.erro ? "—" : "…";
  const fraco = perfil.dados && perfil.dados.pc_fraco;
  const pecas = [
    [MemoryStick, "Memória", m ? `${num(m.ram_gb)} GB` : sem, ""],
    [CircuitBoard, "Placa de vídeo", m ? m.placa_nome || "nenhuma placa AMD ou NVIDIA" : sem, m ? `${gbDaPlaca(m)} na placa` : ""],
    [Cpu, "Processador", m ? m.processador_nome || "não identificado" : sem, m && m.fisicos && m.logicos ? `${m.fisicos} núcleos, ${m.logicos} threads` : ""],
    [HardDrive, "Disco", m && m.disco_livre_gb != null ? `${num(m.disco_livre_gb)} GB livres` : m ? "não identificado" : sem,
      m && m.disco_total_gb != null ? `de ${num(m.disco_total_gb)} GB, na pasta dos dados` : ""],
  ];
  const fila = hrefDe("/fila");
  const avisar = useAvisar();
  const [diag, setDiag] = useState(null);
  const [gerando, setGerando] = useState(false);
  const [medindo, setMedindo] = useState(false);
  const medir = async () => {
    setMedindo(true);
    try { await perfil.recarregar(); avisar("Máquina medida de novo."); }
    finally { setMedindo(false); }
  };
  const config = useConfig();
  const nuvem = !!(config.dados && config.dados.tempos_na_nuvem);
  const trocarNuvem = async () => {
    try { await salvarConfig({ tempos_na_nuvem: !nuvem }); await config.recarregar(); avisar("Salvo."); }
    catch (e) { avisar(e.message || String(e), "erro"); }
  };
  const exportar = async () => {
    setGerando(true);
    try { const r = await exportarDiagnostico(); setDiag(r); avisar(r.msg || "Diagnóstico pronto."); }
    catch (e) { avisar(e.message || String(e), "erro"); }
    finally { setGerando(false); }
  };

  return (
    <>
      <Cab id="aj-t-sistema" titulo="Sistema" selo={<span className="selo">prévia</span>} desc="Sua máquina, a placa de vídeo e o registro para o suporte." />

      {perfil.dados && perfil.dados.onedrive && (
        <p className="aj-aviso" role="alert" data-fn="aj_aviso_onedrive">
          <TriangleAlert className="ico ico-p" aria-hidden="true" />
          <span>A pasta do PANDORA está dentro do OneDrive: a sincronização trava arquivos durante a produção. Mova para fora (ex.: C:\PANDORA).</span>
        </p>
      )}

      <Entra i={0} className="cartao">
        <div className="cartao-cab">
          <span className="rotulo">Perfil da máquina</span>
          <button type="button" className="bt bt-pequeno bt-fantasma" onClick={medir} disabled={medindo} data-fn="si_perfil_da_maquina"><RefreshCw className="ico ico-p" aria-hidden="true" />{medindo ? "Medindo…" : "Medir de novo"}</button>
        </div>
        <div className="aj-perfil" data-fn="si_processador_e_disco">
          {pecas.map(([Ico, rot, valor, meta], n) => (
            <Entra key={rot} i={n} className="aj-peca">
              <Ico className="ico" aria-hidden="true" />
              <span className="rotulo">{rot}</span>
              <span className="aj-peca-valor reticencias" title={valor}>{valor}</span>
              {meta && <span className="aj-peca-meta">{meta}</span>}
            </Entra>
          ))}
        </div>
        <p className="aj-aviso"><Info className="ico ico-p" aria-hidden="true" /><span>Medido ao abrir esta tela; o botão mede de novo. O ajuste sozinho na instalação entra numa atualização.</span></p>
      </Entra>

      <Entra i={1} className="cartao" data-fn="nota_grafico_3d">
        <span className="rotulo">Como ver a placa trabalhando</span>
        <p className="aj-opcao-desc">No Gerenciador de Tarefas (Ctrl+Shift+Esc), aba Desempenho, o gráfico "3D" da placa não mostra o trabalho de IA e pode ficar quase parado
          mesmo com tudo funcionando. Troque um dos gráficos para "Cuda" (ou "Compute_0") e outro para "Video Encode", e olhe durante a Voz e o Render.
          Na etapa Direção a placa fica parada mesmo: só a IA de texto trabalha.</p>
      </Entra>

      <Entra i={1} className="cartao">
        <span className="rotulo">Pegar leve neste PC</span>
        <p className="aj-opcao-desc">O PANDORA mede este computador, recomenda com o porquê e só grava quando você aperta o botão.</p>
        <PegarLeve perfil={perfil} />
        <Opcao ico={Mic} titulo="PC no limite? Narre pela API do Google" data-fn="voz_api_para_pc_no_limite"
          desc="Se a sua placa não roda o motor de voz, ou roda apertada, a narração pode vir do Google Text-to-Speech: 1 milhão de caracteres por mês sem pagar nas vozes mais naturais, com a sua chave e o faturamento ativado no Google Cloud. Fish Audio e ElevenLabs também conectam. Só a narração sai da placa: a legenda e a gravação do vídeo continuam nela.">
          <a className="bt bt-pequeno bt-fantasma" href={hrefDe("/conexoes")}>Abrir Conexões</a>
        </Opcao>
        {perfil.dados && !fraco && (
          <Opcao ico={Mic} titulo="Legenda pela internet (Gemini ou Groq)" para="aj-tempos-nuvem" data-fn="tempos_na_nuvem"
            desc="Desligada, o Whisper da sua placa marca o tempo de cada palavra da legenda. Ligada, todo áudio que o PANDORA transforma em texto (a narração, o vídeo de um link que você manda ouvir e o áudio de referência de uma voz) vai para o Gemini ou o Groq (a sua chave grátis, em Conexões) e a placa fica livre; sem chave, ou se o serviço falhar, a placa faz como sempre. O áudio sai do seu PC: no plano grátis, o Google usa o texto e o áudio enviados.">
            <Chave id="aj-tempos-nuvem" checked={nuvem} onChange={trocarNuvem} disabled={!config.dados} />
            <a className="bt bt-pequeno bt-fantasma" href={hrefDe("/conexoes")}>Abrir Conexões</a>
          </Opcao>
        )}
      </Entra>

      <Entra i={2} className="cartao">
        <span className="rotulo">Produção</span>
        <Opcao ico={Gauge} titulo="Produção mais rápida" para="aj-rapida" breve
          desc="Desligada é o modo qualidade, com todas as passadas de acabamento. Ligada: só a montagem, e cada etapa ganha limite de tempo. Pode ficar mais simples, mas nunca quebrado ou vazio.">
          <Chave id="aj-rapida" disabled />
        </Opcao>
      </Entra>

      <Entra i={3} className="cartao">
        <span className="rotulo">Placa de vídeo</span>
        {fraco && <Opcao ico={TriangleAlert} titulo={<>Modo PC fraco <span className="selo selo-atraso">ligado</span></>} data-fn="modo_pc_fraco"
          desc={<>Esta placa está fora do mínimo, então a montagem roda no processador, limitado (deixa um núcleo livre quando há mais de 2) para o PC não travar, e o arquivo do vídeo é gravado no {fraco}. Grava com a mesma qualidade, só que devagar: deixe produzindo e volte depois. Para ir mais rápido, <span data-fn="modo_pc_fraco_render_ffmpeg">o FFmpeg monta as cenas de foto</span> (nas fotos, cerca de duas vezes mais rápido). As cenas de filmagem e de animação também vão pelo FFmpeg (de 3 a 4 vezes mais rápido); avatar, cartão e os efeitos que ele não faz seguem pelo caminho de sempre. Seu PC não atende aos requisitos mínimos: a voz grátis Edge TTS já funciona sem chave (o texto do roteiro vai pela internet para o serviço de voz da Microsoft); se preferir a voz grátis do Google (Gemini), crie a chave, cole em Conexões e escolha a voz do Gemini na etapa Voz; a mesma chave faz os tempos da legenda <span data-fn="tempos_pausas">(sem chave nenhuma, eles saem das pausas da narração, com aviso)</span>. No plano grátis, o Google usa o texto e o áudio enviados.</>}>
          <a className="bt bt-pequeno" href="https://aistudio.google.com/apikey" target="_blank" rel="noopener noreferrer">Criar a chave grátis do Gemini</a>
          <a className="bt bt-pequeno bt-fantasma" href={hrefDe("/conexoes")}>Abrir Conexões</a>
        </Opcao>}
        <Opcao ico={CircuitBoard} titulo={<>Uma tarefa pesada por vez <span className="selo selo-ok">sempre ligada</span></>}
          desc="Regra fixa: voz, imagens e montagem esperam a vez, para a placa não travar." data-fn="aj_placa">
          <a className="bt bt-pequeno bt-fantasma" href={fila}>Abrir a fila da placa</a>
        </Opcao>
        <Opcao ico={CircleCheck} titulo="Pedir o meu OK antes da placa" desc="A Pandora pergunta antes de começar algo pesado na placa. Ligar e desligar ainda não fica nesta tela; o que está na placa agora você vê na Fila.">
          <a className="bt bt-pequeno bt-fantasma" href={fila} data-fn="aj_ok_placa">Ver a fila da placa</a>
        </Opcao>
        <Opcao ico={Mic} titulo="Motor de voz do PANDORA" desc="Se a voz está ocupando a memória da placa aparece na Fila e pendências.">
          <a className="bt bt-pequeno bt-fantasma" href={fila}>Ver na Fila</a>
        </Opcao>
        <Opcao ico={TriangleAlert} titulo="Placa AMD antiga (sem ROCm)" breve data-fn="si_placa_amd_antiga"
          desc="Perceber a placa antiga antes de usá-la, avisar e seguir por um caminho que funcione nela entra numa atualização." />
        <Opcao ico={Cpu} titulo={fraco ? <>Processador: faz a montagem (deixa um núcleo livre quando há mais de 2) <span className="selo selo-atraso">modo PC fraco</span></>
          : <>Processador: só organização <span className="selo selo-ok">regra fixa</span></>}
          desc={fraco ? "No modo PC fraco a montagem e a legenda rodam no processador, sempre limitado, deixando um núcleo livre quando há mais de 2." : "O trabalho pesado fica na placa. Só se o gravador da placa falhar num trecho, ou faltar memória nela para a legenda, o PANDORA repete aquela parte no processador, mais devagar, e avisa no registro ou no projeto."} data-fn="aj_processador" />
        <Opcao ico={Cpu} titulo={<>Processador: teto de 80% <span className="selo selo-ok">padrão</span></>}
          desc="O PANDORA e tudo o que ele abre (navegador, FFmpeg, Blender) dividem no máximo 80% do processador, com prioridade abaixo do normal, para o PC não travar. Para prender a poucos núcleos: nucleos_cpu no config.json (0 = sem trava)."
          data-fn="pr_um_nucleo_do_processador" />
      </Entra>

      <Entra i={4} className="cartao">
        <Opcao ico={Download} titulo="Exportar diagnóstico" className="aj-sem-topo"
          desc="Junta o registro do PANDORA num .zip, sem chaves nem senhas, para pedir ajuda. Seus vídeos não vão junto. A pasta do arquivo abre sozinha."
          nota={diag && (
            <p className="aj-aviso ok" role="status">
              <CircleCheck className="ico ico-p" aria-hidden="true" />
              <span>{diag.msg || "Diagnóstico pronto."}{diag.arquivo && <span className="aj-caminho">{diag.arquivo}</span>}</span>
            </p>
          )}>
          <button type="button" className="bt bt-pequeno" onClick={exportar} disabled={gerando} data-fn="si_exportar_diagnostico">
            <Download className="ico ico-p" aria-hidden="true" />{gerando ? "Juntando o registro…" : "Exportar diagnóstico"}
          </button>
        </Opcao>
        {!SO_NOVA && (
          <Opcao ico={AppWindow} titulo="Tela clássica" desc="A tela de antes continua funcionando enquanto você testa esta.">
            <a className="bt bt-pequeno bt-fantasma" href="/antigo" target="_blank" rel="noopener noreferrer" data-fn="aj_tela_classica">
              Abrir a tela clássica<ExternalLink className="ico ico-p" aria-hidden="true" />
            </a>
          </Opcao>
        )}
        <Opcao ico={Smartphone} titulo="Ligar o celular" breve data-fn="celular_ligar"
          desc="Acompanhar e aprovar pelo celular, ligado por um código, entra numa atualização." />
      </Entra>
    </>
  );
}
