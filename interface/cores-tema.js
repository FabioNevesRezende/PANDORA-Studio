// Conversão automática de tons roxo/lilás para cinza neutro usada apenas no Tema Escuro (html[data-tema="escuro"]).
// O Tema Clássico mantém todas as cores originais intactas.
function hsl(r, g, b) {
  r /= 255; g /= 255; b /= 255;
  const M = Math.max(r, g, b), m = Math.min(r, g, b), d = M - m, l = (M + m) / 2;
  if (!d) return [0, 0, l];
  const s = d / (1 - Math.abs(2 * l - 1));
  const h = M === r ? ((g - b) / d + 6) % 6 : M === g ? (b - r) / d + 2 : (r - g) / d + 4;
  return [h * 60, s, l];
}
function neutro(r, g, b, a) {
  const [h, s, l] = hsl(r, g, b);
  const roxo = h >= 215 && h <= 325 && s > 0.06;
  if (!roxo) return null;
  if (l < 0.30) { const v = Math.round(10 + l * 75); return [v, v, v, a]; }
  if (l > 0.60) { const v = Math.round(130 + l * 135); const c = Math.min(250, v); return [c, c, c, a]; }
  return [255, 255, 255, +(a * 0.22).toFixed(3)];
}
export function trocarCores(css) {
  return css
    .replace(/#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b/g, (t, h) => {
      if (h.length < 6) h = [...h].map(c => c + c).join("");
      const n = [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16));
      const a = h.length === 8 ? parseInt(h.slice(6), 16) / 255 : 1;
      const o = neutro(...n, a);
      return o ? `rgba(${o.join(",")})` : t;
    })
    .replace(/rgba?\(\s*(\d+)[ ,]+(\d+)[ ,]+(\d+)\s*(?:[,/]\s*([\d.]+%?))?\s*\)/g, (t, r, g, b, a) => {
      const al = a === undefined ? 1 : a.endsWith("%") ? parseFloat(a) / 100 : +a;
      const o = neutro(+r, +g, +b, al);
      return o ? `rgba(${o.join(",")})` : t;
    });
}
