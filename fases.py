import random

import pygame

from config import *
from entidades import (Armadura, Diabrete, Fantasma, Gargula, Golem, Jogador, Morcego, Pista, Porta,
                       na_tela)
from obstaculos import (Alavanca, Chave, Cristal, Estalactite, Grade, JatoFogo, Lava, Mola, PlataformaFragil,
                        PlataformaMovel, Tocha, Vela)
from recursos import carregar_imagem

FASES = [
    {
        "nome": "Biblioteca Proibida",
        "subtitulo": "Livros encantados flutuam entre as estantes.",
        "lugar": "entre as estantes empoeiradas",
        "tema": "biblioteca",
        "cor_fundo": (45, 32, 62),
        "cor_bloco": (115, 82, 60),
        "cor_borda": (170, 125, 80),
        "fundo": "fundo_biblioteca.png",
        "mapa": [
            "##########################################################################################",
            "#.........................................................................#..............#",
            "#.........................................................................#..............#",
            "#.........................................................................#..............#",
            "#.........................................................................#..............#",
            "#.........................................................................#..............#",
            "#.........................................................................#..............#",
            "#.........................................................................#..............#",
            "#.........................................................................#..............#",
            "#..................................m...........................C.**.L.....#..............#",
            "#.............***...............................m.............########....#..............#",
            "#...t.........###.......t................t..............t...............t.|.........t....#",
            "#.........*.*....................*.*.*....................................|..............#",
            "#.........###.................................*.*.*.......................|..............#",
            "#.P..****.........i..^^..*.*.*.HH.........K............i.K.R....^^........|.*.i...*....D.#",
            "###############################.........####XXXXXXXXX#####################################",
        ],
    },
    {
        "nome": "Masmorra das Relíquias",
        "subtitulo": "Lava, armaduras vivas e um baú trancado.",
        "lugar": "dentro do baú das relíquias",
        "tema": "masmorra",
        "cor_fundo": (24, 36, 42),
        "cor_bloco": (82, 88, 98),
        "cor_borda": (70, 120, 80),
        "fundo": "fundo_masmorra.png",
        "mapa": [
            "####################################################################################################",
            "###################################################....................#############################",
            "###################################################....................#############################",
            "###################################################....................#############################",
            "###################################################....................#############################",
            "#........v...v........................#############..........................v...v.................#",
            "#.....................................#############...........f....................................#",
            "#.....................................#############................................................#",
            "#...t..............t................t.#############.....*.*....g.....k...t......m...........t......#",
            "#...........................m.........#############...#################............................#",
            "#.....................................#############................................................#",
            "#..................................................................................................#",
            "#......................*...*....*............................................*...*.................#",
            "#......................##..##..##..................................................................#",
            "#.P..*.*.*.....i....................K.....F...a..F..VV......^^....i.....K..F...F...F......C......D.#",
            "#####################~~~~~~~~~~~~~~#################################################################",
        ],
    },
    {
        "nome": "Torre do Observatório",
        "subtitulo": "Suba até o topo... e cuidado com o Guardião.",
        "lugar": "no parapeito da torre",
        "tema": "torre",
        "cor_fundo": (22, 26, 64),
        "cor_bloco": (98, 92, 125),
        "cor_borda": (170, 165, 200),
        "fundo": "fundo_torre.png",
        "mapa": [
            "####################################################################################################",
            "#..................................................................................................#",
            "#..................................................................................................#",
            "#..................................................................................................#",
            "#............................................K*..**..C.............................................#",
            "#.......................m.....t..............##########............................................#",
            "#.................t................................................................................#",
            "#.................................*.*.............f......####.............m........................#",
            "#.....................*..*...............R..........................m..............................#",
            "#...............####XXXXXXXX###.HH......#####.................................t................t...#",
            "#...........*.................................................###..................................#",
            "#...t......###............................................t........t.............*.........*.......#",
            "#......*........................................................................###.......###......#",
            "#.....###..........................................................................................#",
            "#.P.**.........g....................................a...............*.i.*.g..K..........O........D.#",
            "####################....................############################################################",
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
        self.subtitulo = dados["subtitulo"]
        self.lugar = dados["lugar"]
        self.tema = dados["tema"]
        self.cor_fundo = dados["cor_fundo"]
        self.cor_bloco = dados["cor_bloco"]
        self.cor_borda = dados["cor_borda"]
        self.tempo = 0
        self.cam = (0, 0)

        self.solidos, self.espinhos, self.inimigos = [], [], []
        self.plataformas, self.frageis, self.molas, self.grades = [], [], [], []
        self.cristais, self.velas, self.alavancas = [], [], []
        self.jatos, self.estalactites, self.lavas, self.tochas = [], [], [], []
        self.chave = None
        self.chefe = None
        self.porta = None
        self.inicio = (TILE, TILE)

        mapa = dados["mapa"]
        self.mapa = mapa
        posicao_pista = None
        for lin, linha in enumerate(mapa):
            col = 0
            while col < len(linha):
                c = linha[col]
                x, y = col * TILE, lin * TILE
                chao = y + TILE
                if c == "#":
                    self.solidos.append(pygame.Rect(x, y, TILE, TILE))
                elif c in "HV":
                    blocos = 1
                    while col + blocos < len(linha) and linha[col + blocos] == c:
                        blocos += 1
                    self.plataformas.append(PlataformaMovel(x, y, blocos, c))
                    col += blocos
                    continue
                elif c == "X":
                    self.frageis.append(PlataformaFragil(x, y))
                elif c == "|":
                    self.grades.append(Grade(x, y))
                elif c == "^":
                    self.espinhos.append(pygame.Rect(x + 4, y + TILE // 2, TILE - 8, TILE // 2))
                elif c == "~":
                    self.lavas.append(Lava(x, y))
                elif c == "P":
                    self.inicio = (x + (TILE - Jogador.LARGURA) // 2, chao - Jogador.ALTURA)
                elif c == "C":
                    posicao_pista = (x + TILE // 2, y + TILE // 2)
                elif c == "D":
                    self.porta = Porta(x, chao)
                elif c == "k":
                    self.chave = Chave(x + TILE // 2, y + TILE // 2)
                elif c == "*":
                    self.cristais.append(Cristal(x + TILE // 2, y + TILE // 2))
                elif c == "K":
                    self.velas.append(Vela(x, chao))
                elif c == "L":
                    self.alavancas.append(Alavanca(x, chao))
                elif c == "R":
                    self.molas.append(Mola(x, chao))
                elif c == "F":
                    self.jatos.append(JatoFogo(x, chao, col * 37))
                elif c == "v":
                    self.estalactites.append(Estalactite(x, y))
                elif c == "t":
                    self.tochas.append(Tocha(x, y))
                elif c == "i":
                    self.inimigos.append(Diabrete(x, chao))
                elif c == "m":
                    self.inimigos.append(Morcego(x + TILE // 2, y + TILE // 2))
                elif c == "g":
                    self.inimigos.append(Gargula(x, chao))
                elif c == "f":
                    self.inimigos.append(Fantasma(x + TILE // 2, y + TILE // 2))
                elif c == "a":
                    self.inimigos.append(Armadura(x, chao))
                elif c == "O":
                    self.chefe = Golem(x, chao)
                    self.inimigos.append(self.chefe)
                col += 1

        self.pista = Pista(*posicao_pista, trancada=self.chave is not None)
        self.chave_coletada = False
        self.checkpoint = self.inicio
        self.largura_px = max(len(l) for l in mapa) * TILE
        self.altura_px = len(mapa) * TILE
        self.solidos_frame = self.solidos_atuais()

        self.aleatorio = random.Random(indice + 7)
        self.camada_blocos = self.criar_camada_blocos()
        self.imagem_fundo = carregar_imagem(dados["fundo"], (LARGURA, ALTURA))
        self.ceu = self.criar_ceu()
        self.camadas = [] if self.imagem_fundo else self.criar_camadas()
        self.particulas = [self.nova_particula(True) for _ in range(45)]

    # -- estado da sala --
    def chefe_vivo(self):
        return self.chefe is not None and self.chefe.vida > 0

    def solidos_atuais(self):
        return (self.solidos + [p.rect for p in self.plataformas]
                + [f.rect for f in self.frageis if f.solida()]
                + [g.rect for g in self.grades if not g.aberta])

    def visivel(self, rect, margem=60):
        return (rect.right > self.cam[0] - margem and rect.left < self.cam[0] + LARGURA + margem
                and rect.bottom > self.cam[1] - margem and rect.top < self.cam[1] + ALTURA + margem)

    def alavanca_perto(self, jogador):
        for alavanca in self.alavancas:
            if not alavanca.puxada and jogador.rect.colliderect(alavanca.rect.inflate(44, 20)):
                return alavanca
        return None

    def puxar(self, alavanca):
        alavanca.puxada = True
        for grade in self.grades:
            grade.abrir()

    def atualizar(self, jogador):
        eventos = []
        self.tempo += 1

        for plataforma in self.plataformas:
            apoiado = jogador.apoiado_em(plataforma.rect)
            plataforma.atualizar()
            if apoiado and (plataforma.dx or plataforma.dy):
                jogador.deslocar(plataforma.dx, plataforma.dy)

        for fragil in self.frageis:
            if fragil.estado == "firme" and jogador.apoiado_em(fragil.rect):
                fragil.pisar()
                eventos.append(("som", "desmoronar"))
            fragil.atualizar(jogador)

        for grade in self.grades:
            grade.atualizar()

        for mola in self.molas:
            mola.atualizar()
            if jogador.vy >= 0 and jogador.rect.colliderect(mola.rect):
                jogador.impulsionar(FORCA_MOLA)
                mola.comprimida = 12
                eventos.append(("som", "mola"))

        for estalactite in self.estalactites:
            if estalactite.atualizar(jogador, self.solidos) and self.visivel(estalactite.rect):
                eventos.append(("som", "pedra"))
            if estalactite.perigosa() and jogador.rect.colliderect(estalactite.rect):
                estalactite.quebrar()
                eventos.append(("dano", estalactite.rect.centerx))

        for jato in self.jatos:
            if jato.atualizar() and self.visivel(jato.chama):
                eventos.append(("som", "fogo"))
            if jato.ativo() and jogador.rect.colliderect(jato.chama):
                eventos.append(("dano", jato.chama.centerx))

        for espinho in self.espinhos:
            if jogador.rect.colliderect(espinho):
                eventos.append(("dano", jogador.rect.centerx + jogador.direcao * 10))

        for lava in self.lavas:
            if jogador.rect.colliderect(lava.rect):
                eventos.append(("queda",))
                break

        for cristal in self.cristais:
            if not cristal.coletado and jogador.rect.colliderect(cristal.rect):
                cristal.coletado = True
                eventos.append(("cristal", cristal.rect.center))

        for vela in self.velas:
            if not vela.acesa and jogador.rect.colliderect(vela.rect.inflate(16, 0)):
                vela.acesa = True
                self.checkpoint = vela.ponto
                eventos.append(("checkpoint",))

        if self.chave and not self.chave.coletada and jogador.rect.colliderect(self.chave.rect):
            self.chave.coletada = True
            self.chave_coletada = True
            eventos.append(("chave",))

        self.pista.atualizar()
        self.solidos_frame = self.solidos_atuais()
        self.atualizar_particulas()
        return eventos

    # -- ambiente --
    def nova_particula(self, aleatoria):
        r = self.aleatorio if aleatoria else random
        if self.tema == "biblioteca":
            return {"x": r.uniform(0, LARGURA), "y": r.uniform(0, ALTURA) if aleatoria else -5,
                    "vx": r.uniform(-0.2, 0.2), "vy": r.uniform(0.1, 0.4), "raio": r.choice((1, 1, 2)),
                    "cor": (230, 200, 140)}
        if self.tema == "masmorra":
            return {"x": r.uniform(0, LARGURA), "y": r.uniform(0, ALTURA) if aleatoria else ALTURA + 5,
                    "vx": r.uniform(-0.3, 0.3), "vy": r.uniform(-1.0, -0.4), "raio": r.choice((1, 2)),
                    "cor": r.choice(((255, 140, 40), (255, 90, 30), (255, 200, 90)))}
        return {"x": r.uniform(0, LARGURA) if aleatoria else LARGURA + 5, "y": r.uniform(0, ALTURA),
                "vx": r.uniform(-2.5, -1.2), "vy": r.uniform(-0.1, 0.3), "raio": 1,
                "cor": (200, 210, 255)}

    def atualizar_particulas(self):
        for p in self.particulas:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            if p["y"] > ALTURA + 10 or p["y"] < -10 or p["x"] < -10 or p["x"] > LARGURA + 10:
                p.update(self.nova_particula(False))

    # -- montagem do cenário --
    def criar_bloco(self):
        imagem = carregar_imagem("bloco.png", (TILE, TILE))
        if imagem:
            return imagem
        bloco = pygame.Surface((TILE, TILE))
        bloco.fill(self.cor_bloco)
        rejunte = ajustar_cor(self.cor_bloco, 0.6)
        claro = ajustar_cor(self.cor_bloco, 1.15)
        for linha in range(3):
            y = linha * 16
            pygame.draw.line(bloco, rejunte, (0, y), (TILE, y), 2)
            deslocamento = 0 if linha % 2 == 0 else 12
            for x in range(deslocamento, TILE, 24):
                pygame.draw.line(bloco, rejunte, (x, y), (x, y + 16), 2)
            pygame.draw.line(bloco, claro, (0, y + 2), (TILE, y + 2))
        for _ in range(10):
            x, y = self.aleatorio.randrange(TILE), self.aleatorio.randrange(TILE)
            bloco.set_at((x, y), ajustar_cor(self.cor_bloco, self.aleatorio.uniform(0.75, 1.2)))
        return bloco

    def criar_camada_blocos(self):
        camada = pygame.Surface((self.largura_px, self.altura_px), pygame.SRCALPHA)
        bloco = self.criar_bloco()
        for rect in self.solidos:
            camada.blit(bloco, rect)
            lin, col = rect.y // TILE, rect.x // TILE
            if lin > 0 and self.mapa[lin - 1][col] != "#":
                pygame.draw.rect(camada, self.cor_borda, (rect.x, rect.y, TILE, 5))
                if self.tema == "masmorra":
                    for i in range(4):
                        x = rect.x + 6 + i * 11
                        pygame.draw.line(camada, self.cor_borda, (x, rect.y + 5), (x + 2, rect.y + 10), 2)
            if lin < len(self.mapa) - 1 and self.mapa[lin + 1][col] != "#":
                pygame.draw.rect(camada, ajustar_cor(self.cor_bloco, 0.45), (rect.x, rect.bottom - 4, TILE, 4))
        return camada.convert_alpha()

    def criar_ceu(self):
        ceu = pygame.Surface((LARGURA, ALTURA))
        for y in range(ALTURA):
            ceu.fill(ajustar_cor(self.cor_fundo, 0.55 + 0.6 * y / ALTURA), (0, y, LARGURA, 1))
        if self.tema == "torre":
            for _ in range(120):
                x, y = self.aleatorio.randrange(LARGURA), self.aleatorio.randrange(ALTURA)
                tom = self.aleatorio.randint(150, 255)
                ceu.set_at((x, y), (tom, tom, 255))
            pygame.draw.circle(ceu, (60, 60, 90), (780, 90), 56)
            pygame.draw.circle(ceu, (240, 240, 215), (780, 90), 40)
            pygame.draw.circle(ceu, (215, 215, 190), (768, 82), 8)
            pygame.draw.circle(ceu, (215, 215, 190), (792, 102), 5)
        return ceu

    def criar_camada(self, fator):
        largura = LARGURA + int((self.largura_px - LARGURA) * fator) + 2
        altura = ALTURA + int((self.altura_px - ALTURA) * fator) + 2
        return pygame.Surface((largura, altura), pygame.SRCALPHA), fator

    def criar_camadas(self):
        longe, f1 = self.criar_camada(0.25)
        perto, f2 = self.criar_camada(0.5)
        r = self.aleatorio
        escuro = ajustar_cor(self.cor_fundo, 0.75)
        mais_escuro = ajustar_cor(self.cor_fundo, 0.5)
        if self.tema == "biblioteca":
            for x in range(60, longe.get_width(), 260):
                janela = pygame.Rect(x, 90, 70, 170)
                pygame.draw.rect(longe, (35, 45, 95), janela, border_top_left_radius=35, border_top_right_radius=35)
                pygame.draw.line(longe, escuro, (janela.centerx, janela.y), (janela.centerx, janela.bottom), 4)
                pygame.draw.line(longe, escuro, (janela.x, janela.y + 80), (janela.right, janela.y + 80), 4)
                pygame.draw.polygon(longe, (90, 110, 170, 40), [(janela.x, janela.bottom), (janela.right, janela.bottom),
                                                                (janela.right + 60, longe.get_height()),
                                                                (janela.x + 20, longe.get_height())])
            cores_livros = [(130, 40, 40), (40, 80, 120), (60, 110, 60), (140, 110, 40), (90, 50, 110)]
            for x in range(0, perto.get_width(), 210):
                estante = pygame.Rect(x + 20, 140, 130, perto.get_height() - 140)
                pygame.draw.rect(perto, (40, 26, 30), estante)
                for y in range(estante.y + 10, estante.bottom - 30, 56):
                    livro_x = estante.x + 8
                    while livro_x < estante.right - 14:
                        largura_livro = r.randint(7, 13)
                        altura_livro = r.randint(30, 44)
                        cor = ajustar_cor(r.choice(cores_livros), 0.55)
                        pygame.draw.rect(perto, cor, (livro_x, y + 46 - altura_livro, largura_livro, altura_livro))
                        livro_x += largura_livro + 1
                    pygame.draw.rect(perto, (60, 40, 35), (estante.x, y + 46, estante.w, 6))
        elif self.tema == "masmorra":
            for y in range(0, longe.get_height(), 30):
                deslocamento = 0 if (y // 30) % 2 == 0 else 40
                for x in range(-deslocamento, longe.get_width(), 80):
                    pygame.draw.rect(longe, escuro, (x, y, 78, 28), 1)
            for x in range(80, perto.get_width(), 300):
                arco = pygame.Rect(x, 180, 160, perto.get_height() - 180)
                pygame.draw.rect(perto, mais_escuro, arco, border_top_left_radius=80, border_top_right_radius=80)
                pygame.draw.rect(perto, escuro, arco.inflate(16, 0), 10, border_top_left_radius=88,
                                 border_top_right_radius=88)
            for x in range(200, perto.get_width(), 340):
                comprimento = r.randint(140, 300)
                for y in range(0, comprimento, 14):
                    pygame.draw.ellipse(perto, (70, 70, 80), (x - 4, y, 8, 14), 2)
        else:
            for x in range(-100, longe.get_width(), 180):
                altura = r.randint(80, 170)
                base = longe.get_height()
                pygame.draw.polygon(longe, (25, 28, 60), [(x, base), (x + 110, base - altura), (x + 220, base)])
            for x in range(40, perto.get_width(), 280):
                coluna = pygame.Rect(x, 0, 46, perto.get_height())
                pygame.draw.rect(perto, mais_escuro, coluna)
                pygame.draw.rect(perto, escuro, coluna, 3)
                janela = pygame.Rect(x + 110, 150, 60, 110)
                pygame.draw.rect(perto, (15, 18, 45), janela, border_top_left_radius=30, border_top_right_radius=30)
                pygame.draw.rect(perto, escuro, janela, 4, border_top_left_radius=30, border_top_right_radius=30)
        return [(longe.convert_alpha(), f1), (perto.convert_alpha(), f2)]

    # -- desenho --
    def desenhar_fundo(self, tela, cam):
        if self.imagem_fundo:
            tela.blit(self.imagem_fundo, (0, 0))
            return
        tela.blit(self.ceu, (0, 0))
        for camada, fator in self.camadas:
            tela.blit(camada, (-int(cam[0] * fator), -int(cam[1] * fator)))

    def desenhar(self, tela, cam):
        self.desenhar_fundo(tela, cam)
        for tocha in self.tochas:
            tocha.desenhar(tela, cam, self.tempo)
        tela.blit(self.camada_blocos, (-cam[0], -cam[1]))
        for lava in self.lavas:
            if self.visivel(lava.rect):
                lava.desenhar(tela, cam, self.tempo)
        for grupo in (self.plataformas, self.frageis, self.grades, self.molas, self.jatos,
                      self.estalactites, self.alavancas):
            for objeto in grupo:
                objeto.desenhar(tela, cam)
        for grupo in (self.velas, self.cristais):
            for objeto in grupo:
                objeto.desenhar(tela, cam, self.tempo)
        if self.chave:
            self.chave.desenhar(tela, cam, self.tempo)
        for espinho in self.espinhos:
            r = na_tela(espinho, cam)
            for i in range(3):
                base_x = r.x + i * r.w // 3
                pygame.draw.polygon(tela, (200, 200, 215), [(base_x, r.bottom), (base_x + r.w // 6, r.y),
                                                            (base_x + r.w // 3, r.bottom)])
        self.porta.desenhar(tela, cam)
        self.pista.desenhar(tela, cam)

    def desenhar_frente(self, tela):
        for p in self.particulas:
            pygame.draw.circle(tela, p["cor"], (int(p["x"]), int(p["y"])), p["raio"])
