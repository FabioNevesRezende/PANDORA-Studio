# Som

Medido separando voz e efeitos num filme de 60 s e conferido em outros.

## Níveis
- Voz: cerca de -16,2 LUFS, seca, próxima, rápida.
- Efeitos: cerca de -24,4 LUFS isolados, cerca de 8 dB abaixo da voz. Regra prática: efeito de 50 a 70 % do nível do narrador.
- Mistura final: cerca de -15,5 LUFS integrado, variação (LRA) de 1,9 LU, pico verdadeiro perto de -0,2 dB (bem comprimido). O misturador do motor normaliza para cerca de -15 LUFS.
- SEM música de fundo. Sem som tonal sustentado. Ritmo (BPM) não é parâmetro.

## Mapa de eventos
| evento na imagem | som | nível (da voz) | quando |
|---|---|---|---|
| troca de pose, entrada de personagem | estalo ou toque suave, banda média, 40 a 120 ms | 50 a 60 % | no quadro da troca |
| objetos entrando um a um | um estalo por item, tom subindo um pouco | 50 % | em cada item |
| giro radial, borrão lateral | whoosh curto (0,3 a 0,6 s) | 60 % | começa 0,1 s antes do corte |
| inclinação de câmera | whoosh suave subindo | 50 % | durante a inclinação |
| impacto (lápide, porta, engasgo) | baque grave mais chiado de poeira | 65 a 70 % | no quadro do impacto |
| relâmpago | estalo mais trovão grave | 55 % | em cada raio |
| guardas marchando | passos no ritmo | 50 % | em cada balanço |
| cena de crime ou noite | chuva leve de fundo | 30 % | durante o plano |
| cozinha | fogo crepitando de fundo | 30 % | durante o plano |
| ícone de jogo "+1" | blip curto de 8 bits (não sino) | 50 % | no pop |

Medido: mais de 40 estalos em 60 s (quase todos a até 0,15 s de uma troca de pose ou entrada); cerca de 129 eventos no total.

## Regras
- Voz em primeiro lugar. Efeito nunca em cima de palavra-chave importante.
- Nunca sino, sininho, brilho (shimmer) nem jingle.
- Sons vêm do gerador do motor (ruído e osciladores) ou são livres de direitos; registre a origem de qualquer som novo.
- Monte `cues.json` pela coluna de efeito do storyboard.
