// PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
// SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
import AvisoGemini from "./AvisoGemini.jsx";
import AvisoGoogle from "./AvisoGoogle.jsx";

// o que a pessoa lê antes de colar a chave, e o "entendi" da cobrança: na janela de Conexões e no Configure para mim (Ajustes)
export default function AvisoDaChave({ s, aceito, setAceito }) {
  return (
    <>
      {s.aviso === "google" && <AvisoGoogle />}
      {s.id === "gemini" && <AvisoGemini />}
      {s.aviso && (
        <label className="cx-aceite">
          <input type="checkbox" checked={aceito} onChange={e => setAceito(e.target.checked)} />
          <span>Li o aviso: a cobrança é na minha conta do Google, por minha conta e risco.</span>
        </label>
      )}
    </>
  );
}
