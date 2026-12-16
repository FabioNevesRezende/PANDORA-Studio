// PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
// SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
import { useEffect, useState } from "react";
import { api } from "../../api.js";

// GET /api/ias-do-pc traz os modelos da conta do Antigravity e do OpenCode: leva alguns segundos na 1ª vez (o servidor
// guarda a lista por 10 min). A tela abre com a lista rápida do /api/config e troca o plano quando a lista chega;
// um pedido só por abertura da página, dividido entre as telas (falhou: a próxima tela tenta de novo).
let pedido = null;

function lerUmaVez() {
  if (!pedido) {
    pedido = api("/api/ias-do-pc").then(r => r.ias || [], e => { pedido = null; throw e; });
  }
  return pedido;
}

export function useIasDoPc(config) {
  const rapida = ((config || {}).inteligencia || {}).ias_do_pc || [];
  const [lista, setLista] = useState(null);
  useEffect(() => {
    let viva = true;
    lerUmaVez().then(l => { if (viva) setLista(l); }, () => {});  // sem a lista, fica o plano rápido
    return () => { viva = false; };
  }, []);
  return lista || rapida;
}
