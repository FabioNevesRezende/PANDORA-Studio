# Composição do quadro: o que há dentro de um plano

## Pilha 2,5D, de trás para frente
1. **Cenário**: lugar fotorrealista, sem pessoas, coerente com a época. Desfocado de 1 a 3 px sempre que alguém está perto da lente.
2. **Vida ao fundo**: 1 a 3 pessoas que andam ou se mexem sozinhas (passantes num corredor, gente numa área aberta). Sempre um degrau mais desfocadas que o sujeito.
3. **Apresentador**: testemunha, nunca o sujeito. Posições possíveis: no meio de uma multidão (abertura), agarrado a uma grade (perigo), filmando na borda direita, espiando ao lado de uma porta, parado numa porta, bem longe no fim de um corredor, minúsculo numa plataforma pequena ou num barquinho (escala).
4. **Sujeito**: corpo fotorrealista com rosto de desenho. Nítido, no centro ou num terço. O rosto fica abaixo da faixa da legenda (y maior que 330 de 1920).
5. **Oclusores em primeiro plano**: grade, batente de porta, travesseiro e cobertor, pessoa de costas. Cobrem parte do sujeito para dar profundidade e deixar os corpos "dentro" do mundo (pernas sob o cobertor, personagem atrás da grade, barco atrás da amurada).
6. **No máximo um rabisco**: "?" vermelho, Zz, notas, balão, linhas de apito, anéis na água.
7. **Legenda**: uma palavra em maiúsculas, faixa do alto (ver `legendas.md`).

## Quatro profundidades (outra forma de ver)
| profundidade | o que mora ali | tratamento |
|---|---|---|
| fundo | o lugar | levemente desfocado quando há personagem perto; nunca nítido atrás de um close |
| meio | o elenco que atua | nítido; ali o olho pousa |
| perto | pessoa de costas, grade, batente, mãos | maior, cortado pela borda do quadro, às vezes desfocado |
| camada de cima | legenda e um rabisco | chapado, nunca mais de um rabisco |

## Regras de composição
- Um sujeito só, centrado ou num terço vertical, com o rosto abaixo da faixa da legenda.
- Sempre algo na borda do quadro (ombro cortado, porta, grade, apresentador espiando): o quadro é uma janela para um mundo maior, não um pôster.
- Multidões são fileiras de frente para a câmera com ombros sobrepostos; o sujeito fica na fileira do meio, com roupa de outra cor.
- Grades, batentes e amuradas ficam NA FRENTE de quem está atrás delas.
- A escala conta a história: apresentador minúsculo ao lado de algo gigante; algo enorme visto de um barco pequeno; gente pequena num corredor grande.
- Plano de ponto de vista com mão entrando no quadro é permitido. Elemento de primeiro plano que passa perto da lente fica desfocado. Dá para trocar o foco entre apresentador e sujeito.

## Nada fica parado: camadas de vida
1. Câmera sempre numa curva medida (ver `camera-e-movimento.md`).
2. Personagens respiram e balançam, cada um com fase própria; o fundo anda ou se mexe; músicos arqueiam; a multidão empurra.
3. O mundo se move: água sobe e escorre, ondas chegam, coisas descem em cordas visíveis, navio ou objeto inclina e desliza, bloco de gelo ou boia balança. Todo plano sem ação de personagem tem pelo menos um movimento do mundo.
4. Atuação na palavra: dormindo, olhos se abrem; deita, olhos fecham 1 s depois; alguém entra e levanta a mão; inclinação de cabeça na percepção lenta; apito durante "distraindo".
5. Impactos tremem a câmera e o tremor atravessa o corte.
6. Detalhes que vendem: cordas visíveis, linhas do apito, água no chão e onda, anéis onde algo cai na água, Zz subindo, elenco respirando.

## Cor e acabamento
- Brilho médio de uma janela noturna medida: 69 de 255. Média de cor do acabamento: R 0,44, G 0,36, B 0,40; pretos em cerca de 0,09. Sem granulação estilizada nem filtro: o cenário carrega a cor.
- Paleta de cena escura (aproximada): quase preto, azul-marinho escuro, marrom quente escuro, cinza-quente, bege, bege claro. Os tons mais claros ficam para o sujeito.

## Rabiscos
"?" vermelho, Zz, notas de música, balão de fala, coração, X vermelho num olho, linhas de apito. Entram com pequeno exagero (0,15 a 0,25 s, ~0,2 s de mola) e balançam de leve enquanto ficam. Um por vez.

## O que se aprendeu errando
- Elenco estático parece barato: cada personagem precisa de imagem própria e de vida de espera.
- Borda verde e marca do gerador destroem o acabamento: usar recorte com remoção do verde e apagar a marca.
- Não duplicar personagem ao gerar de novo uma camada; conte as pessoas do plano.
- Apresentador sem rosto (vazio escuro) nas mesmas poses; nunca imagem de pessoa real conhecida.
- Caixa do apresentador medida num quadro com zoom e depois escalada de novo pela câmera = tamanho dobrado. Use caixa fixa em planos de abertura com recuo.
- Caminhantes: um só caminho direcional; virados para onde andam; entram e saem fora da tela ou atrás de um oclusor; ninguém some no meio da tela; ninguém anda de costas nem repete vai e volta.

## Exemplo inventado de quadro
Corredor de pensão à noite. Cenário azul-marinho desfocado 2 px; ao fundo, uma hóspede de roupão cruza devagar (um degrau mais desfocada). Meio: o "você" sentado na cama, rosto abaixo de y 330, olhos arregalados. Perto: batente da porta cortando o canto esquerdo e o apresentador espiando por ele. Rabisco: um "?" vermelho. Mundo: luz do corredor tremendo.
