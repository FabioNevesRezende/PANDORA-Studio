// PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
// SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
import { useState } from "react";
import { Wrench } from "lucide-react";
import { hrefDe } from "../../rota.js";
import { abrirConserte } from "../../casco/abrirConserte.js";

// cartão do Início (13/12): quem tinha problema não achava o Conserte o PANDORA na barra; aqui a pessoa escreve o bug e
// clica no botão: a janela do conserto abre, confere o PC e o texto vai sozinho para o chat de suporte
export default function CartaoConserte() {
  const [bug, setBug] = useState("");
  const consertar = ev => {
    ev.preventDefault();
    abrirConserte(null, bug.trim());
    setBug("");
  };
  return (
    <form className="aviso-movimento cartao-conserte" onSubmit={consertar} data-fn="suporte_aviso_inicio">
      <Wrench className="ico ico-p" aria-hidden="true" />
      <div className="cartao-conserte-corpo">
        <strong>Problemas com o PANDORA? Ele se conserta.</strong>
        <span data-fn="conserte_escreva_o_bug">
          Escreva o bug que está tendo e clique em Conserte o PANDORA: ele confere o seu PC, ajusta o PANDORA para ele e propõe
          o conserto. Nada muda sem o seu clique.
        </span>
        <div className="cartao-conserte-linha">
          <input className="campo" value={bug} onChange={ev => setBug(ev.target.value)} aria-label="O bug que está tendo"
            placeholder="Ex.: o roteiro não sai do lugar" maxLength={2000} />
          <button type="submit" className="bt bt-pequeno bt-principal">Conserte o PANDORA</button>
        </div>
        <a className="texto-p" href={hrefDe("/ajustes?secao=suporte")}>Converse com o chat do PANDORA</a>
      </div>
    </form>
  );
}
