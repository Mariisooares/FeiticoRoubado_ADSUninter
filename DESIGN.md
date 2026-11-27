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

| Sala | Desafios |
|---|---|
| Biblioteca Proibida | Diabretes, morcego, espinhos |
| Masmorra das Relíquias | Abismos, mais inimigos |
| Torre do Observatório | Gárgulas que cospem fogo |

## Mistério
A cada partida o jogo sorteia:
1. o **culpado**, entre 5 suspeitos;
2. **quais 3 tipos de pista** aparecem e em qual sala, entre 6 tipos possíveis;
3. o **texto** que descreve cada pista (2 versões por tipo).

O sorteio garante que as 3 pistas juntas apontem para um único suspeito. Cada
característica é compartilhada por 2 ou 3 suspeitos, então nenhuma pista sozinha
revela o culpado: o jogador precisa cruzar as pistas com as fichas. Na acusação,
as fichas mostram só as características descobertas na partida.

| Suspeito | Lacre | Mão | Vestígio | Perfume | Calçado | Familiar |
|---|---|---|---|---|---|---|
| Lorde Corvane Draemir (alquimista) | negra | esquerda | pó de ouro | enxofre | botas de couro | corvo |
| Lady Isolde Vasthorn (herdeira) | negra | direita | cinzas de sálvia | lavanda | sandálias | gato |
| Mestre Aldric Penhaven (bibliotecário) | vermelha | esquerda | cinzas de sálvia | lavanda | sandálias | corvo |
| Irmã Maelis Thornwood (curandeira) | vermelha | direita | pó de ouro | lavanda | botas de couro | gato |
| Sir Bram Kestrel (capitão da guarda) | vermelha | direita | cinzas de sálvia | enxofre | botas de couro | corvo |

## Condições
- **Vitória:** passar pelas 3 salas e acusar o suspeito certo.
- **Derrota:** perder as 3 vidas, o tempo acabar (6 minutos até o amanhecer) ou
  acusar o suspeito errado.

## Inimigos
- **Diabrete:** anda de um lado para o outro e não cai das plataformas (2 feitiços).
- **Morcego:** voa em ondas (1 feitiço).
- **Gárgula:** parada, cospe fogo quando o jogador se aproxima (4 feitiços).
