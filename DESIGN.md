# O Feitiço Roubado — Documento de Design

## Premissa
Na véspera da coroação do jovem rei Theodric, o **Grimório das Sete Chamas** foi roubado da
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
| E | Examinar pista / abrir baú / puxar alavanca / abrir porta |
| ESC | Pausar |

## Estrutura
1. **Menu** → **História** → **Como jogar** (corações, vidas, cristais, velas e tecla E) → Sala 1 →
   Sala 2 → Sala 3 → **Salão do Conselho** (acusação).
2. Cada sala tem **1 pista** e uma **porta selada**, que só abre depois de a pista ser examinada.
3. As salas são maiores que a tela: a câmera acompanha o jogador na horizontal e na vertical,
   e o fundo tem camadas que se movem em velocidades diferentes (efeito parallax).

| Sala | Desafios | Objetivo extra |
|---|---|---|
| Biblioteca Proibida | Livros voadores (plataformas móveis), piso que desmorona, runa de impulso (mola), espinhos, diabretes, morcegos | Puxar a alavanca (no alto, ao lado do portão) para abrir o portão de ferro antes da porta; o jogador vê o portão subindo |
| Masmorra das Relíquias | Lava, pedras sobre a lava, estalactites que caem, jatos de fogo, elevador mágico, armadura viva, fantasma, gárgula | Achar a chave para abrir o baú onde está a pista |
| Torre do Observatório | Escalada, piso que desmorona sobre o abismo, livro voador, mola até o topo, fantasma, armadura | Derrotar o **Guardião de Pedra** (chefe) para liberar a porta |

## Itens
| Item | Efeito |
|---|---|
| Cristal de mana | A cada 30 cristais, ganha 1 vida (máximo de 5). O HUD mostra o progresso, por exemplo "9/30" |
| Vela (checkpoint) | Ao tocar, ela acende. São 2 velas por sala (na Torre, a segunda fica antes do Guardião) |
| Chave | Abre o baú trancado da masmorra |

## Corações e vidas
O HUD mostra os **corações** (saúde, 3 por vida) e as **vidas** (ícone do mago com "x3").
- **Golpe** (monstro, feitiço inimigo, espinho, fogo, estalactite): tira 1 coração; o mago é
  empurrado para trás, continua onde está e fica 1,5 s piscando, sem levar dano.
- **Acabaram os corações:** perde 1 vida, volta para a última vela acesa (ou para o início da
  sala) e os corações enchem de novo.
- **Abismo ou lava:** tira 1 coração e leva de volta à última vela.
- **Acabaram as vidas:** fim de jogo.
Inimigos derrotados, cristais e chave continuam com o jogador; o tempo continua correndo.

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
- **Derrota:** perder as 3 vidas, o tempo acabar (10 minutos até o amanhecer) ou
  acusar o suspeito errado.
- Na vitória, a tela final mostra o tempo restante até o amanhecer.

## Inimigos
- **Diabrete:** anda de um lado para o outro e não cai das plataformas (2 feitiços).
- **Morcego:** voa em ondas (1 feitiço).
- **Gárgula:** parada, cospe fogo quando o jogador se aproxima (4 feitiços).
- **Fantasma:** atravessa paredes e persegue o jogador devagar (2 feitiços).
- **Armadura viva:** patrulha; ao ver o jogador, treme e investe correndo (3 feitiços).
- **Guardião de Pedra (chefe):** acorda quando o jogador se aproxima, arremessa pedras e,
  com metade da vida, fica mais rápido e passa a saltar (14 feitiços).
