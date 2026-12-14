// PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
// SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
import { useState } from "react";
import { Lock, Pause } from "lucide-react";
import { useAvisar } from "../../casco/avisos.jsx";
import { pausar } from "./dadosProducao.js";
import { emBlocos } from "./dadosRoteiro.js";
import { DoisToques } from "./PdPecas.jsx";

// com o vídeo produzindo, os blocos ficam só para ler: a tela diz por quê e pausa dali mesmo (13/12, relato do Ramon:
// "não consigo alterar apenas um bloco do roteiro"). Os textos dos blocos apontam para cá (aria-describedby="rt-travado")
export default function RoteiroTravado({ p, id, fila, recarregar }) {
  const avisar = useAvisar();
  const [pausando, setPausando] = useState(false);
  const escrevendo = p.etapa_atual === "roteiro";
  const depois = emBlocos(p) ? "edite o bloco e clique em Salvar e refazer só o que mudou." : "edite o texto e salve.";

  const confirmar = async () => {
    setPausando(true);
    try {
      const r = await pausar(id);
      avisar(!r.ok ? "Nada rodando para pausar." : escrevendo ? "Escrita do roteiro cancelada. O roteiro anterior continua."
        : "Produção pausada. Agora dá para editar os blocos.");
      if (fila && fila.recarregar) fila.recarregar();
      await recarregar();
    } catch (er) { avisar(er.message, "erro"); }
    finally { setPausando(false); }
  };

  return (
    <div className="rt-travado" id="rt-travado" role="status">
      <Lock className="ico ico-p" aria-hidden="true" />
      <p className="texto-p">
        {escrevendo ? "A Pandora está escrevendo o roteiro: o texto fica travado até ela terminar."
          : `O texto está travado porque o vídeo está sendo produzido. Para mudar: pause a produção, ${depois}`}
      </p>
      <DoisToques className="bt bt-pequeno" sim={escrevendo ? "Sim, cancelar" : "Sim, pausar"} disabled={pausando} aoConfirmar={confirmar}
        aviso={escrevendo ? "A escrita em andamento é perdida." : "A etapa em andamento para; o que já ficou pronto continua guardado."}>
        <Pause className="ico ico-p" />{pausando ? "Pausando…" : escrevendo ? "Cancelar a escrita" : "Pausar a produção"}
      </DoisToques>
    </div>
  );
}
