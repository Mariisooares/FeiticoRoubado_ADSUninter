# O Feitiço Roubado — Documento de Design (1 página)

## Premissa
Na véspera da coroação do jovem rei, o **Grimório das Sete Chamas** foi roubado da
**Academia Arcana de Valdris**. Sem ele, o feitiço que protege o reino se desfaz ao
amanhecer. O jogador é um aprendiz de mago e investigador da Ordem: precisa vasculhar
três salas, reunir pistas e acusar o traidor diante do Conselho.

## Gênero
Plataforma 2D com ação (feitiços) e uma etapa final de dedução (detetive).

## Controles (exibidos no menu)
| Tecla | Ação |
|---|---|
| Setas / A D | Mover |
| Espaço (W / seta para cima) | Pular (segurar = pulo mais alto) |
| Z | Lançar feitiço |
| E | Examinar pista / abrir porta |
| ESC | Pausar |

## Estrutura
1. **Menu** (título + controles) → **História** → 3 salas → **Salão do Conselho** (acusação).
2. Cada sala tem **1 pista** e uma **porta selada**, que só abre depois de a pista ser examinada.

| Sala | Pista revela | Desafios |
|---|---|---|
| Biblioteca Proibida | Cor da cera do lacre | Diabretes, morcego, espinhos |
| Masmorra das Relíquias | Mão usada pelo ladrão | Abismos, mais inimigos |
| Torre do Observatório | Vestígio deixado na fuga | Gárgulas que cospem fogo |

## Mistério
O culpado é **sorteado a cada partida** entre 3 suspeitos. Cada pista revela uma
característica do culpado; o jogador cruza as pistas com as fichas dos suspeitos.

| Suspeito | Lacre | Mão | Vestígio |
|---|---|---|---|
| Lorde Corvane Draemir (alquimista) | cera negra | esquerda | pó de ouro |
| Lady Isolde Vasthorn (herdeira) | cera negra | direita | cinzas de sálvia |
| Mestre Aldric Penhaven (bibliotecário) | cera vermelha | esquerda | cinzas de sálvia |

## Condições
- **Vitória:** passar pelas 3 salas e acusar o suspeito certo.
- **Derrota:** perder as 3 vidas, o tempo acabar (6 minutos até o amanhecer) ou
  acusar o suspeito errado.

## Inimigos
- **Diabrete:** anda de um lado para o outro e não cai das plataformas (2 feitiços).
- **Morcego:** voa em ondas (1 feitiço).
- **Gárgula:** parada, cospe fogo quando o jogador se aproxima (4 feitiços).
