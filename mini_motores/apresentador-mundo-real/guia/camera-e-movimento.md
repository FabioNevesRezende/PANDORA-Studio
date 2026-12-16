# Câmera e movimento: números medidos

Medidas quadro a quadro, a 30 fps nativos, em quadro de 1080 x 1920. Os números completos estão em `reference/ANIMATION_CURVE_PRESETS.json` e em `reference/measured/refease.json`. Use-os no código; este guia diz quando usar cada um.

## Curva suave padrão
Tabela de 21 pontos (0 a 1) tirada da média normalizada de empurrões de câmera: começo suave, meio firme, pouso suave. Os valores estão em `reference/measured/refease.json` (também em `reference_ease_21pt` do arquivo de predefinições; o primeiro é 0, o último 1, passando por 0,2981 no ponto 6 e 0,5183 no ponto 10). Todo movimento, de câmera e de elementos, usa essa curva. Nunca linear.

## Predefinições de câmera
| nome | o que faz | números |
|---|---|---|
| empurrão (push) | zoom lento durante o plano | 4 a 11% (valores por plano de 1,037 a 1,143); casos grandes 1,32 e 1,69 em planos de 3,5 s |
| abertura com recuo (punch_out) | só no começo do vídeo, depois segura | zoom 1,335 para 1,0 em 6 quadros (0,2 s) |
| busca com tremor (seek_jerk) | empurrão mais tremor horizontal, tocado cru, sem suavizar; atravessa o corte quando a ação continua (estrondo e depois acordar) | empurrão de 6%; tremor de 5 a 14 px |
| tremor de impacto (impact_shake) | batida física | 10 a 30 px, decaindo em 0,6 a 1,6 s; horizontal ~sin(71 t), vertical ~cos(53 t) |
| pan lateral | varrer a cena | 180 a 650 px (corredor 286, multidão 182, sala 654) |
| recuo (pull_back) | transição | ~1,2 para 1,0 em 0,25 s; um grande recuo (até 0,5x) serve para tempo passando |
| passagem de câmera (camera_pass) | entrada rápida de 0,28 s com borrão de movimento, depois tremor leve de mão | 0,28 s |
| rolagem (roll) | objeto inclinando; queda de câmera acompanha queda de personagem | conforme o objeto |

- Ao longo de uma corrida de plano, o empurrão mediano é de cerca de 0,9% por 0,25 s (3,7% por segundo). Extremos de 0,90 a 1,10 por passo são os recuos e empurrões grandes. O deslocamento lateral mediano é 16 px por passo (parte vem de camadas se movendo em separado: é paralaxe).
- Suavização: gaussiana de 7 pontos [0,05; 0,1; 0,2; 0,3; 0,2; 0,1; 0,05] em toda curva de câmera, menos nos planos de busca com tremor.
- Quando um sujeito grande se move (um corredor passa), a curva medida pega o movimento dele: trate como zoom apenas e adicione o tremor da predefinição.

## Escolha da câmera pela emoção
- Curiosidade, tensão crescendo: empurrão.
- Escala, tempo passando, revelação do tamanho: recuo.
- Algo bate, cai, estoura: tremor de impacto, que continua no corte seguinte.
- Procura, susto: busca com tremor.
- Algo inclina (navio, mesa, prédio): rolagem.
- Todo plano se move; plano parado não existe.

## Movimento de sujeitos e mundo
- Respirar e balançar em torno dos pés, cada um com fase própria (balanço ~0,5 grau, respiração menor que 1%).
- Troca de pose em cima do verbo. Quedas e deslizes são movimentos rápidos de entrada suave (0,5 a 1 s). Rabiscos entram em 0,15 a 0,25 s com exagero.
- Profundidade: elemento de primeiro plano (cabeça, ombros, mão) passa perto da lente, desfocado; troca de foco entre apresentador e sujeito; desfoque de 1 a 3 px no cenário quando há alguém perto; fundo um degrau mais desfocado.
- Saída de plano: corte seco, ou um borrão feito por alguém passando rápido pela lente (celular girando, corpo passando) que esconde o corte.

## Arquivos medidos
- `refease.json`: a tabela de 21 pontos da curva de suavização.
- `ANIMATION_CURVE_PRESETS.json`: predefinições de câmera (empurrão, soco de abertura, tremor de impacto, panorâmica, recuo).
- Os números de corte, ritmo, legenda e som estão escritos nos guias `ritmo-e-cortes.md`, `legendas.md` e `som.md`.

## Exemplo inventado
Plano de 2,8 s com o "você" encarando uma porta que treme: empurrão de 6% na curva de 21 pontos; em 1,1 s uma batida na porta, tremor de impacto de 20 px decaindo em 1,0 s; no corte seguinte (o apresentador espiando), o tremor continua por mais 0,4 s.
