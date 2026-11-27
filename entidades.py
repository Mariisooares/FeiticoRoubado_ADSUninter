"""Personagens e objetos do jogo: jogador, inimigos, feitiços, pista e porta.

Cada classe tenta carregar uma imagem da pasta "imagens"; se não encontrar,
desenha uma versão provisória com formas geométricas.
"""
import math

import pygame

from config import *
from recursos import carregar_imagem


def mover_e_colidir(ent, solidos):
    """Move a entidade no eixo X e depois no Y, empurrando-a para fora dos blocos.
    Retorna True se ela bateu numa parede no eixo X."""
    bateu_parede = False
    ent.x += ent.vx
    ent.rect.x = round(ent.x)
    for bloco in solidos:
        if ent.rect.colliderect(bloco):
            if ent.vx > 0:
                ent.rect.right = bloco.left
            elif ent.vx < 0:
                ent.rect.left = bloco.right
            ent.x = ent.rect.x
            bateu_parede = True

    ent.y += ent.vy
    ent.rect.y = round(ent.y)
    ent.no_chao = False
    for bloco in solidos:
        if ent.rect.colliderect(bloco):
            if ent.vy > 0:
                ent.rect.bottom = bloco.top
                ent.no_chao = True
            elif ent.vy < 0:
                ent.rect.top = bloco.bottom
            ent.vy = 0
            ent.y = ent.rect.y
    return bateu_parede


def desenhar_imagem(tela, imagem, rect, virar=False):
    if virar:
        imagem = pygame.transform.flip(imagem, True, False)
    tela.blit(imagem, rect)


# ---------------------------------------------------------------- jogador
class Jogador:
    LARGURA, ALTURA = 32, 44

    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, self.LARGURA, self.ALTURA)
        self.x, self.y = float(x), float(y)
        self.vx = self.vy = 0.0
        self.empurrao = 0.0
        self.no_chao = False
        self.direcao = 1
        self.vidas = VIDAS_INICIAIS
        self.recarga = 0
        self.invencivel = 0
        self.imagem = carregar_imagem("mago.png", (self.LARGURA, self.ALTURA))

    def reposicionar(self, x, y):
        self.x, self.y = float(x), float(y)
        self.rect.topleft = (x, y)
        self.vx = self.vy = self.empurrao = 0.0

    def atualizar(self, teclas, solidos):
        direcao = 0
        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            direcao -= 1
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            direcao += 1
        if direcao:
            self.direcao = direcao

        self.vx = direcao * VEL_JOGADOR + self.empurrao
        self.empurrao *= 0.85
        if abs(self.empurrao) < 0.2:
            self.empurrao = 0
        self.vy = min(self.vy + GRAVIDADE, VEL_MAX_QUEDA)
        mover_e_colidir(self, solidos)

        if self.recarga > 0:
            self.recarga -= 1
        if self.invencivel > 0:
            self.invencivel -= 1

    def pular(self):
        if self.no_chao:
            self.vy = FORCA_PULO
            self.no_chao = False
            return True
        return False

    def soltar_pulo(self):
        # soltar o botão cedo deixa o pulo mais baixo
        if self.vy < -5:
            self.vy = -5

    def lancar_feitico(self):
        if self.recarga > 0:
            return None
        self.recarga = RECARGA_FEITICO
        x = self.rect.centerx + self.direcao * 20
        return Projetil(x, self.rect.centery - 6, self.direcao * VEL_FEITICO, "jogador")

    def sofrer_dano(self, origem_x):
        if self.invencivel > 0:
            return False
        self.vidas -= 1
        self.invencivel = FRAMES_INVENCIVEL
        self.vy = -8
        self.empurrao = 7 if self.rect.centerx >= origem_x else -7
        return True

    def desenhar(self, tela, cam_x):
        if self.invencivel and (self.invencivel // 5) % 2 == 0:
            return  # efeito de piscar
        r = self.rect.move(-cam_x, 0)
        if self.imagem:
            desenhar_imagem(tela, self.imagem, r, virar=self.direcao < 0)
            return
        # mago provisório: manto, rosto, chapéu e cajado
        pygame.draw.rect(tela, COR_MANTO, (r.x, r.y + 14, r.w, r.h - 14), border_radius=6)
        pygame.draw.circle(tela, COR_PELE, (r.centerx, r.y + 14), 8)
        pygame.draw.polygon(tela, COR_CHAPEU, [(r.x - 3, r.y + 9), (r.right + 3, r.y + 9),
                                               (r.centerx + self.direcao * 8, r.y - 16)])
        pygame.draw.circle(tela, (20, 20, 30), (r.centerx + self.direcao * 4, r.y + 14), 2)
        cajado_x = r.centerx + self.direcao * 19
        pygame.draw.line(tela, (130, 85, 45), (cajado_x, r.y + 10), (cajado_x, r.bottom), 3)
        pygame.draw.circle(tela, COR_FEITICO, (cajado_x, r.y + 8), 5)


# ---------------------------------------------------------------- feitiços
class Projetil:
    def __init__(self, x, y, vx, dono):
        self.rect = pygame.Rect(0, 0, 14, 14)
        self.rect.center = (x, y)
        self.x = float(self.rect.x)
        self.vx = vx
        self.dono = dono          # "jogador" ou "inimigo"
        self.vida = 70
        self.ativo = True

    def atualizar(self, solidos):
        self.x += self.vx
        self.rect.x = round(self.x)
        self.vida -= 1
        if self.vida <= 0 or self.rect.collidelist(solidos) != -1:
            self.ativo = False

    def desenhar(self, tela, cam_x):
        cor = COR_FEITICO if self.dono == "jogador" else COR_FOGO
        cx, cy = self.rect.centerx - cam_x, self.rect.centery
        rastro = -1 if self.vx > 0 else 1
        for i in range(1, 4):
            pygame.draw.circle(tela, cor, (cx + rastro * i * 7, cy), 7 - i * 2)
        pygame.draw.circle(tela, cor, (cx, cy), 8)
        pygame.draw.circle(tela, BRANCO, (cx, cy), 4)


# ---------------------------------------------------------------- inimigos
class Inimigo:
    VIDA_MAX = 1
    COR = (200, 60, 60)

    def __init__(self, x, y, largura, altura):
        self.rect = pygame.Rect(x, y, largura, altura)
        self.x, self.y = float(x), float(y)
        self.vx = self.vy = 0.0
        self.no_chao = False
        self.vida = self.VIDA_MAX
        self.piscar = 0

    def levar_dano(self):
        self.vida -= 1
        self.piscar = 8

    def atualizar(self, solidos, jogador, projeteis):
        if self.piscar:
            self.piscar -= 1

    def cor(self):
        return BRANCO if self.piscar else self.COR


class Diabrete(Inimigo):
    """Anda de um lado para o outro e vira ao achar parede ou beirada."""
    VIDA_MAX = 2
    COR = (200, 60, 60)

    def __init__(self, x, chao_y):
        super().__init__(x + 6, chao_y - 36, 36, 36)
        self.vx = 1.6
        self.imagem = carregar_imagem("diabrete.png", (36, 36))

    def atualizar(self, solidos, jogador, projeteis):
        super().atualizar(solidos, jogador, projeteis)
        self.vy = min(self.vy + GRAVIDADE, VEL_MAX_QUEDA)
        if mover_e_colidir(self, solidos):
            self.vx = -self.vx
        elif self.no_chao:
            frente = self.rect.right + 2 if self.vx > 0 else self.rect.left - 4
            sonda = pygame.Rect(frente, self.rect.bottom + 2, 2, 2)
            if sonda.collidelist(solidos) == -1:
                self.vx = -self.vx

    def desenhar(self, tela, cam_x):
        r = self.rect.move(-cam_x, 0)
        if self.imagem:
            desenhar_imagem(tela, self.imagem, r, virar=self.vx < 0)
            return
        cor = self.cor()
        pygame.draw.polygon(tela, (90, 20, 20), [(r.x + 6, r.y + 8), (r.x + 2, r.y - 6), (r.x + 14, r.y + 4)])
        pygame.draw.polygon(tela, (90, 20, 20), [(r.right - 6, r.y + 8), (r.right - 2, r.y - 6), (r.right - 14, r.y + 4)])
        pygame.draw.ellipse(tela, cor, r)
        olho = 1 if self.vx > 0 else -1
        for dx in (-7, 7):
            pygame.draw.circle(tela, (255, 230, 80), (r.centerx + dx + olho * 3, r.y + 14), 4)
            pygame.draw.circle(tela, PRETO, (r.centerx + dx + olho * 4, r.y + 14), 2)


class Morcego(Inimigo):
    """Voa em ondas em volta do ponto onde nasceu."""
    VIDA_MAX = 1
    COR = (90, 70, 120)

    def __init__(self, centro_x, centro_y):
        super().__init__(centro_x - 17, centro_y - 11, 34, 22)
        self.base_x, self.base_y = centro_x, centro_y
        self.tempo = 0
        self.imagem = carregar_imagem("morcego.png", (34, 22))

    def atualizar(self, solidos, jogador, projeteis):
        super().atualizar(solidos, jogador, projeteis)
        self.tempo += 1
        self.rect.centerx = round(self.base_x + math.sin(self.tempo * 0.025) * 120)
        self.rect.centery = round(self.base_y + math.sin(self.tempo * 0.1) * 18)

    def desenhar(self, tela, cam_x):
        r = self.rect.move(-cam_x, 0)
        if self.imagem:
            desenhar_imagem(tela, self.imagem, r)
            return
        cor = self.cor()
        bater = 8 if (self.tempo // 6) % 2 else -4
        pygame.draw.polygon(tela, cor, [(r.centerx, r.centery), (r.x - 6, r.centery - bater), (r.x + 4, r.bottom)])
        pygame.draw.polygon(tela, cor, [(r.centerx, r.centery), (r.right + 6, r.centery - bater), (r.right - 4, r.bottom)])
        pygame.draw.circle(tela, cor, r.center, 9)
        pygame.draw.circle(tela, (255, 80, 80), (r.centerx - 3, r.centery - 2), 2)
        pygame.draw.circle(tela, (255, 80, 80), (r.centerx + 3, r.centery - 2), 2)


class Gargula(Inimigo):
    """Fica parada e cospe fogo quando o jogador chega perto."""
    VIDA_MAX = 4
    COR = (130, 130, 140)
    INTERVALO = 110

    def __init__(self, x, chao_y):
        super().__init__(x + 4, chao_y - 44, 40, 44)
        self.espera = self.INTERVALO
        self.olhando = -1
        self.imagem = carregar_imagem("gargula.png", (40, 44))

    def atualizar(self, solidos, jogador, projeteis):
        super().atualizar(solidos, jogador, projeteis)
        dx = jogador.rect.centerx - self.rect.centerx
        dy = abs(jogador.rect.centery - self.rect.centery)
        self.olhando = 1 if dx > 0 else -1
        if self.espera > 0:
            self.espera -= 1
        elif abs(dx) < 450 and dy < 90:
            projeteis.append(Projetil(self.rect.centerx + self.olhando * 24,
                                      self.rect.y + 14, self.olhando * 5, "inimigo"))
            self.espera = self.INTERVALO

    def desenhar(self, tela, cam_x):
        r = self.rect.move(-cam_x, 0)
        if self.imagem:
            desenhar_imagem(tela, self.imagem, r, virar=self.olhando < 0)
            return
        cor = self.cor()
        pygame.draw.rect(tela, (90, 90, 100), (r.x - 2, r.bottom - 10, r.w + 4, 10))
        pygame.draw.rect(tela, cor, (r.x + 4, r.y + 8, r.w - 8, r.h - 16), border_radius=8)
        pygame.draw.polygon(tela, cor, [(r.x + 4, r.y + 14), (r.x - 8, r.y), (r.x + 12, r.y + 8)])
        pygame.draw.polygon(tela, cor, [(r.right - 4, r.y + 14), (r.right + 8, r.y), (r.right - 12, r.y + 8)])
        brilho = (255, 60, 30) if self.espera < 30 else (150, 40, 30)   # avisa antes de atirar
        pygame.draw.circle(tela, brilho, (r.centerx - 6, r.y + 18), 4)
        pygame.draw.circle(tela, brilho, (r.centerx + 6, r.y + 18), 4)


# ---------------------------------------------------------------- objetos
class Pista:
    def __init__(self, centro_x, centro_y):
        self.rect = pygame.Rect(0, 0, 28, 28)
        self.rect.center = (centro_x, centro_y)
        self.tempo = 0
        self.coletada = False
        self.imagem = carregar_imagem("pista.png", (28, 28))

    def atualizar(self):
        self.tempo += 1

    def desenhar(self, tela, cam_x):
        if self.coletada:
            return
        flutua = math.sin(self.tempo * 0.08) * 5
        r = self.rect.move(-cam_x, flutua)
        brilho = pygame.Surface((70, 70), pygame.SRCALPHA)
        raio = 28 + math.sin(self.tempo * 0.15) * 4
        pygame.draw.circle(brilho, (255, 220, 120, 70), (35, 35), raio)
        tela.blit(brilho, (r.centerx - 35, r.centery - 35))
        if self.imagem:
            tela.blit(self.imagem, r)
            return
        pygame.draw.rect(tela, (240, 225, 180), r.inflate(-6, 0), border_radius=3)
        pygame.draw.rect(tela, (170, 130, 80), (r.x, r.y, r.w, 5), border_radius=2)
        pygame.draw.rect(tela, (170, 130, 80), (r.x, r.bottom - 5, r.w, 5), border_radius=2)
        pygame.draw.circle(tela, (180, 30, 30), r.center, 5)


class Porta:
    def __init__(self, x, chao_y):
        self.rect = pygame.Rect(x, chao_y - 2 * TILE, TILE, 2 * TILE)
        self.aberta = False
        self.imagem = carregar_imagem("porta.png", (TILE, 2 * TILE))

    def desenhar(self, tela, cam_x):
        r = self.rect.move(-cam_x, 0)
        if self.aberta:
            brilho = pygame.Surface((r.w + 30, r.h + 30), pygame.SRCALPHA)
            pygame.draw.ellipse(brilho, (255, 220, 120, 60), brilho.get_rect())
            tela.blit(brilho, (r.x - 15, r.y - 15))
        if self.imagem:
            tela.blit(self.imagem, r)
        else:
            pygame.draw.rect(tela, (95, 60, 35), r, border_top_left_radius=24, border_top_right_radius=24)
            for i in range(1, 3):
                x = r.x + i * r.w // 3
                pygame.draw.line(tela, (70, 42, 25), (x, r.y + 8), (x, r.bottom), 2)
            pygame.draw.circle(tela, DOURADO, (r.right - 10, r.centery + 6), 4)
        if not self.aberta:   # selo mágico
            pygame.draw.circle(tela, (170, 60, 220), r.center, 12, 3)
            pygame.draw.line(tela, (170, 60, 220), (r.centerx - 8, r.centery - 8), (r.centerx + 8, r.centery + 8), 3)
            pygame.draw.line(tela, (170, 60, 220), (r.centerx + 8, r.centery - 8), (r.centerx - 8, r.centery + 8), 3)
