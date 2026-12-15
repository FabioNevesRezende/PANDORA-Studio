// A saída vai para pandora/web/nova (commitada): o cliente não precisa de Node. O Python serve em /nova com a credencial.
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { readFileSync } from 'node:fs';
import { trocarCores } from './cores-tema.js';

// O CSS é um só para o programa inteiro. O que a entrada (main.jsx) carrega é de todos; qualquer outro arquivo de src/estilo
// é de uma tela e sai CERCADO: só vale dentro de quem tem a classe e-<arquivo>, que ferramentas/juntar_telas.py põe em cada
// endereço. Sem a cerca, em 01/12 a tela do projeto desmontou o Início e o painel (.pedido e .seg-pilula com o mesmo nome).
const COMUNS = new Set([...readFileSync(new URL('./src/main.jsx', import.meta.url), 'utf8').matchAll(/estilo\/([\w-]+)\.css/g)].map(m => m[1]));

function separarKeyframes(css) {
  let fora = '', dentro = '', i = 0;
  const quadros = /@(?:-webkit-)?keyframes\s+[\w-]+\s*\{/g;
  for (let q; (q = quadros.exec(css));) {
    let j = quadros.lastIndex;
    for (let n = 1; n && j < css.length; j++) n += (css[j] === '{') - (css[j] === '}');
    dentro += css.slice(i, q.index);
    fora += css.slice(q.index, j) + '\n';
    i = quadros.lastIndex = j;
  }
  return [fora, dentro + css.slice(i)];
}

function cercarCss() {
  return {
    name: 'pandora-cerca-css',
    enforce: 'pre',
    transform(css, id) {
      const m = /\/src\/estilo\/([\w-]+)\.css(?:$|\?)/.exec(id.replace(/\\/g, '/'));
      if (!m) return null;
      // o compactador de CSS, ao ver "backdrop-filter" seguido de "-webkit-backdrop-filter", ficava só com o segundo, que o
      // Chrome não entende: o vidro fosco sumia. Sem o prefixo na fonte, ele mesmo põe os dois na saída.
      css = css.replace(/-webkit-backdrop-filter\s*:[^;}]+;?/g, '');
      if (m[1] === 'tema') return { code: css, map: null };
      const [fora, corpo] = separarKeyframes(css);
      const escuro = trocarCores(corpo);
      const mudou = escuro !== corpo;
      if (COMUNS.has(m[1])) {
        const blocoEscuro = mudou ? `\n@scope (html[data-tema="escuro"]) {\n${escuro.replace(/:root\b/g, ':scope')}\n}\n` : '';
        return { code: `${fora}${corpo}${blocoEscuro}`, map: null };
      }
      const blocoEscuro = mudou ? `\n@scope (html[data-tema="escuro"] .e-${m[1]}) {\n${escuro}\n}\n` : '';
      return { code: `${fora}@scope (.e-${m[1]}) {\n${corpo}\n}${blocoEscuro}\n`, map: null };
    },
  };
}

export default defineConfig({
  plugins: [cercarCss(), react()],
  base: '/nova/',
  build: {
    outDir: '../pandora/web/nova',
    emptyOutDir: true,
    sourcemap: false, // o servidor não entrega .map
    rollupOptions: {
      output: {
        // um ponto só por nome de arquivo (regra do servidor) e nome previsível para a parte paga (Shorts)
        entryFileNames: 'assets/[name]-[hash].js',
        chunkFileNames: 'assets/[name]-[hash].js',
        assetFileNames: 'assets/[name]-[hash][extname]',
      },
    },
  },
});
