"""As 3 salas do jogo, desenhadas como mapas de texto.

Legenda:  # bloco   . vazio   P jogador   C pista   D porta
          i diabrete   m morcego   g gárgula   ^ espinhos
"""
import pygame

from config import *
from entidades import Diabrete, Gargula, Jogador, Morcego, Pista, Porta
from recursos import carregar_imagem

FASES = [
    {
        "nome": "Biblioteca Proibida",
        "lugar": "entre as estantes empoeiradas",   # onde a pista é achada
        "cor_fundo": (45, 32, 62),
        "cor_bloco": (115, 82, 60),
        "fundo": "fundo_biblioteca.png",
        "mapa": [
            "##################################################",
            "#................................................#",
            "#................................................#",
            "#................................................#",
            "#................................................#",
            "#...............................C................#",
            "#.............................#####..............#",
            "#...................m............................#",
            "#.......####............#####.........###........#",
            "#.P............i.....^^............i...........D.#",
            "##################################################",
        ],
    },
    {
        "nome": "Masmorra das Relíquias",
        "lugar": "junto à cela das relíquias",
        "cor_fundo": (24, 36, 42),
        "cor_bloco": (82, 88, 98),
        "fundo": "fundo_masmorra.png",
        "mapa": [
            "##################################################",
            "#................................................#",
            "#................................................#",
            "#................................................#",
            "#................................................#",
            "#.......................................C........#",
            "#.....................................#####......#",
            "#..........m..................m..................#",
            "#...............###...............###............#",
            "#.P.....i...........i............i......^^.....D.#",
            "############..#############..#####################",
        ],
    },
    {
        "nome": "Torre do Observatório",
        "lugar": "no parapeito da torre",
        "cor_fundo": (22, 26, 64),
        "cor_bloco": (98, 92, 125),
        "fundo": "fundo_torre.png",
        "mapa": [
            "##################################################",
            "#................................................#",
            "#................................................#",
            "#...........................C....................#",
            "#..........................####..................#",
            "#...................m............g...............#",
            "#.........###...................#####............#",
            "#.......................m........................#",
            "#.....###......###....................###........#",
            "#.P.........i............^^...g.......i........D.#",
            "####################..############################",
        ],
    },
]

TOTAL_FASES = len(FASES)


def ajustar_cor(cor, fator):
    return tuple(max(0, min(255, int(c * fator))) for c in cor)


class Fase:
    def __init__(self, indice):
        dados = FASES[indice]
        self.indice = indice
        self.nome = dados["nome"]
        self.lugar = dados["lugar"]
        self.cor_fundo = dados["cor_fundo"]
        self.cor_bloco = dados["cor_bloco"]
        self.solidos, self.espinhos, self.inimigos = [], [], []
        self.pista = self.porta = None
        self.inicio = (TILE, TILE)

        mapa = dados["mapa"]
        for lin, linha in enumerate(mapa):
            for col, c in enumerate(linha):
                x, y = col * TILE, lin * TILE
                chao = y + TILE   # parte de baixo da célula
                if c == "#":
                    self.solidos.append(pygame.Rect(x, y, TILE, TILE))
                elif c == "^":
                    self.espinhos.append(pygame.Rect(x + 4, y + TILE // 2, TILE - 8, TILE // 2))
                elif c == "P":
                    self.inicio = (x + (TILE - Jogador.LARGURA) // 2, chao - Jogador.ALTURA)
                elif c == "C":
                    self.pista = Pista(x + TILE // 2, y + TILE // 2)
                elif c == "D":
                    self.porta = Porta(x, chao)
                elif c == "i":
                    self.inimigos.append(Diabrete(x, chao))
                elif c == "m":
                    self.inimigos.append(Morcego(x + TILE // 2, y + TILE // 2))
                elif c == "g":
                    self.inimigos.append(Gargula(x, chao))
        self.largura_px = max(len(l) for l in mapa) * TILE

        self.imagem_bloco = carregar_imagem("bloco.png", (TILE, TILE))
        self.imagem_fundo = carregar_imagem(dados["fundo"], (LARGURA, ALTURA))
        self.fundo = self.criar_degrade()

    def criar_degrade(self):
        fundo = pygame.Surface((LARGURA, ALTURA))
        for y in range(ALTURA):
            fundo.fill(ajustar_cor(self.cor_fundo, 0.55 + 0.6 * y / ALTURA), (0, y, LARGURA, 1))
        return fundo

    def desenhar(self, tela, cam_x):
        self.desenhar_fundo(tela, cam_x)
        for bloco in self.solidos:
            r = bloco.move(-cam_x, 0)
            if r.right < 0 or r.left > LARGURA:
                continue
            if self.imagem_bloco:
                tela.blit(self.imagem_bloco, r)
            else:
                pygame.draw.rect(tela, self.cor_bloco, r)
                pygame.draw.rect(tela, ajustar_cor(self.cor_bloco, 0.6), r, 2)
                pygame.draw.line(tela, ajustar_cor(self.cor_bloco, 1.3), (r.x + 2, r.y + 2), (r.right - 3, r.y + 2), 2)
        for espinho in self.espinhos:
            r = espinho.move(-cam_x, 0)
            for i in range(3):
                base_x = r.x + i * r.w // 3
                pygame.draw.polygon(tela, (200, 200, 215), [(base_x, r.bottom), (base_x + r.w // 6, r.y),
                                                            (base_x + r.w // 3, r.bottom)])
        self.porta.desenhar(tela, cam_x)
        self.pista.desenhar(tela, cam_x)

    def desenhar_fundo(self, tela, cam_x):
        if self.imagem_fundo:
            tela.blit(self.imagem_fundo, (0, 0))
            return
        tela.blit(self.fundo, (0, 0))
        # colunas e janelas que andam mais devagar que o cenário (efeito parallax)
        cor_coluna = ajustar_cor(self.cor_fundo, 0.7)
        for i in range(self.largura_px // 220 + 2):
            x = int(i * 220 - cam_x * 0.4)
            if -160 < x < LARGURA + 60:
                pygame.draw.rect(tela, cor_coluna, (x, 0, 40, ALTURA))
                if i % 2 == 0:
                    janela = pygame.Rect(x + 90, 110, 50, 90)
                    pygame.draw.rect(tela, (28, 36, 78), janela,
                                     border_top_left_radius=25, border_top_right_radius=25)
                    pygame.draw.circle(tela, (230, 230, 200), (janela.centerx + 6, janela.y + 32), 9)
