import math

import pygame

from config import *
from recursos import carregar_imagem


def mover_e_colidir(ent, solidos):
    bateu_parede = False
    ent.x += ent.vx
    ent.rect.x = round(ent.x)
    for i in ent.rect.collidelistall(solidos):
        bloco = solidos[i]
        if not ent.rect.colliderect(bloco):
            continue
        if ent.vx > 0:
            ent.rect.right = bloco.left
        elif ent.vx < 0:
            ent.rect.left = bloco.right
        ent.x = ent.rect.x
        bateu_parede = True

    ent.y += ent.vy
    ent.rect.y = round(ent.y)
    ent.no_chao = False
    for i in ent.rect.collidelistall(solidos):
        bloco = solidos[i]
        if not ent.rect.colliderect(bloco):
            continue
        if ent.vy > 0:
            ent.rect.bottom = bloco.top
            ent.no_chao = True
        elif ent.vy < 0:
            ent.rect.top = bloco.bottom
        ent.vy = 0
        ent.y = ent.rect.y
    return bateu_parede


def beirada_a_frente(ent, solidos):
    frente = ent.rect.right + 2 if ent.vx > 0 else ent.rect.left - 4
    sonda = pygame.Rect(frente, ent.rect.bottom + 2, 2, 2)
    return sonda.collidelist(solidos) == -1


def na_tela(rect, cam):
    return rect.move(-cam[0], -cam[1])


def desenhar_imagem(tela, imagem, rect, virar=False):
    if virar:
        imagem = pygame.transform.flip(imagem, True, False)
    tela.blit(imagem, rect)


# -- jogador --
class Jogador:
    LARGURA, ALTURA = 32, 44

    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, self.LARGURA, self.ALTURA)
        self.x, self.y = float(x), float(y)
        self.vx = self.vy = 0.0
        self.empurrao = 0.0
        self.no_chao = False
        self.impulsionado = False
        self.direcao = 1
        self.vidas = VIDAS_INICIAIS
        self.coracoes = CORACOES
        self.recarga = 0
        self.invencivel = 0
        self.imagem = carregar_imagem("mago.png", (self.LARGURA, self.ALTURA))

    def reposicionar(self, x, y):
        self.x, self.y = float(x), float(y)
        self.rect.topleft = (x, y)
        self.vx = self.vy = self.empurrao = 0.0
        self.impulsionado = False

    def deslocar(self, dx, dy):
        self.x += dx
        self.y += dy
        self.rect.topleft = (round(self.x), round(self.y))

    def apoiado_em(self, rect):
        pes = pygame.Rect(self.rect.x, self.rect.bottom, self.rect.w, 1)
        return self.vy >= 0 and pes.colliderect(rect)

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
            self.empurrao = 0.0
        self.vy = min(self.vy + GRAVIDADE, VEL_MAX_QUEDA)
        mover_e_colidir(self, solidos)
        if self.no_chao:
            self.impulsionado = False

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

    def impulsionar(self, forca):
        self.vy = forca
        self.no_chao = False
        self.impulsionado = True

    def recuar(self, origem_x):
        self.vy = -7
        self.no_chao = False
        self.impulsionado = False
        self.empurrao = 6 if self.rect.centerx >= origem_x else -6

    def soltar_pulo(self):
        if not self.impulsionado and self.vy < -5:
            self.vy = -5

    def lancar_feitico(self):
        if self.recarga > 0:
            return None
        self.recarga = RECARGA_FEITICO
        x = self.rect.centerx + self.direcao * 20
        return Projetil(x, self.rect.centery - 6, self.direcao * VEL_FEITICO, "jogador")

    def desenhar(self, tela, cam):
        if self.invencivel and (self.invencivel // 5) % 2 == 0:
            return
        r = na_tela(self.rect, cam)
        if self.imagem:
            desenhar_imagem(tela, self.imagem, r, virar=self.direcao < 0)
            return
        pygame.draw.rect(tela, COR_MANTO, (r.x, r.y + 14, r.w, r.h - 14), border_radius=6)
        pygame.draw.circle(tela, COR_PELE, (r.centerx, r.y + 14), 8)
        pygame.draw.polygon(tela, COR_CHAPEU, [(r.x - 3, r.y + 9), (r.right + 3, r.y + 9),
                                               (r.centerx + self.direcao * 8, r.y - 16)])
        pygame.draw.circle(tela, (20, 20, 30), (r.centerx + self.direcao * 4, r.y + 14), 2)
        cajado_x = r.centerx + self.direcao * 19
        pygame.draw.line(tela, (130, 85, 45), (cajado_x, r.y + 10), (cajado_x, r.bottom), 3)
        pygame.draw.circle(tela, COR_FEITICO, (cajado_x, r.y + 8), 5)


# -- feitiços --
class Projetil:
    def __init__(self, x, y, vx, dono, vy=0.0, gravidade=0.0, tipo="feitico"):
        tamanho = 18 if tipo == "pedra" else 14
        self.rect = pygame.Rect(0, 0, tamanho, tamanho)
        self.rect.center = (x, y)
        self.x, self.y = float(self.rect.x), float(self.rect.y)
        self.vx, self.vy = vx, vy
        self.gravidade = gravidade
        self.dono = dono
        self.tipo = tipo
        self.vida = 240 if tipo == "pedra" else 70
        self.ativo = True
        self.imagem = carregar_imagem("pedra.png", (tamanho, tamanho)) if tipo == "pedra" else None

    def atualizar(self, solidos):
        self.vy += self.gravidade
        self.x += self.vx
        self.y += self.vy
        self.rect.topleft = (round(self.x), round(self.y))
        self.vida -= 1
        if self.vida <= 0 or self.rect.collidelist(solidos) != -1:
            self.ativo = False

    def desenhar(self, tela, cam):
        cx, cy = self.rect.centerx - cam[0], self.rect.centery - cam[1]
        if self.tipo == "pedra":
            if self.imagem:
                tela.blit(self.imagem, self.imagem.get_rect(center=(cx, cy)))
                return
            pygame.draw.circle(tela, (95, 85, 80), (cx, cy), 9)
            pygame.draw.circle(tela, (140, 128, 118), (cx - 2, cy - 2), 5)
            return
        cor = COR_FEITICO if self.dono == "jogador" else COR_FOGO
        rastro = -1 if self.vx > 0 else 1
        for i in range(1, 4):
            pygame.draw.circle(tela, cor, (cx + rastro * i * 7, cy), 7 - i * 2)
        pygame.draw.circle(tela, cor, (cx, cy), 8)
        pygame.draw.circle(tela, BRANCO, (cx, cy), 4)


# -- inimigos --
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
        elif self.no_chao and beirada_a_frente(self, solidos):
            self.vx = -self.vx

    def desenhar(self, tela, cam):
        r = na_tela(self.rect, cam)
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

    def desenhar(self, tela, cam):
        r = na_tela(self.rect, cam)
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

    def desenhar(self, tela, cam):
        r = na_tela(self.rect, cam)
        if self.imagem:
            desenhar_imagem(tela, self.imagem, r, virar=self.olhando < 0)
            return
        cor = self.cor()
        pygame.draw.rect(tela, (90, 90, 100), (r.x - 2, r.bottom - 10, r.w + 4, 10))
        pygame.draw.rect(tela, cor, (r.x + 4, r.y + 8, r.w - 8, r.h - 16), border_radius=8)
        pygame.draw.polygon(tela, cor, [(r.x + 4, r.y + 14), (r.x - 8, r.y), (r.x + 12, r.y + 8)])
        pygame.draw.polygon(tela, cor, [(r.right - 4, r.y + 14), (r.right + 8, r.y), (r.right - 12, r.y + 8)])
        brilho = (255, 60, 30) if self.espera < 30 else (150, 40, 30)
        pygame.draw.circle(tela, brilho, (r.centerx - 6, r.y + 18), 4)
        pygame.draw.circle(tela, brilho, (r.centerx + 6, r.y + 18), 4)


class Fantasma(Inimigo):
    VIDA_MAX = 2
    COR = (200, 220, 255)

    def __init__(self, centro_x, centro_y):
        super().__init__(centro_x - 17, centro_y - 20, 34, 40)
        self.tempo = 0
        self.direcao = 1
        self.imagem = carregar_imagem("fantasma.png", (34, 40))

    def atualizar(self, solidos, jogador, projeteis):
        super().atualizar(solidos, jogador, projeteis)
        self.tempo += 1
        dx = jogador.rect.centerx - self.rect.centerx
        dy = jogador.rect.centery - self.rect.centery
        distancia = math.hypot(dx, dy)
        if 0 < distancia < 420:
            self.x += dx / distancia * 1.1
            self.y += dy / distancia * 1.1
            self.direcao = 1 if dx > 0 else -1
        self.rect.x = round(self.x)
        self.rect.y = round(self.y + math.sin(self.tempo * 0.08) * 6)

    def desenhar(self, tela, cam):
        r = na_tela(self.rect, cam)
        alfa = int(150 + math.sin(self.tempo * 0.1) * 60)
        if self.imagem:
            imagem = self.imagem.copy()
            if self.direcao < 0:
                imagem = pygame.transform.flip(imagem, True, False)
            imagem.set_alpha(alfa)
            tela.blit(imagem, r)
            return
        corpo = pygame.Surface((r.w, r.h), pygame.SRCALPHA)
        cor = (*self.cor(), alfa)
        pygame.draw.ellipse(corpo, cor, (0, 0, r.w, r.h - 8))
        ondas = [(0, r.h // 2)]
        for i in range(5):
            x = i * r.w // 4
            ondas.append((x, r.h - (0 if i % 2 == 0 else 8)))
        ondas.append((r.w, r.h // 2))
        pygame.draw.polygon(corpo, cor, ondas)
        olho = 3 * self.direcao
        pygame.draw.ellipse(corpo, (30, 30, 60, 230), (r.w // 2 - 10 + olho, 12, 7, 10))
        pygame.draw.ellipse(corpo, (30, 30, 60, 230), (r.w // 2 + 3 + olho, 12, 7, 10))
        tela.blit(corpo, r)


class Armadura(Inimigo):
    VIDA_MAX = 3
    COR = (150, 160, 175)

    def __init__(self, x, chao_y):
        super().__init__(x + 6, chao_y - 46, 36, 46)
        self.direcao = 1
        self.estado = "patrulha"
        self.timer = 0
        self.imagem = carregar_imagem("armadura.png", (48, 46))
        self.tempo = 0

    def atualizar(self, solidos, jogador, projeteis):
        super().atualizar(solidos, jogador, projeteis)
        self.tempo += 1
        self.vy = min(self.vy + GRAVIDADE, VEL_MAX_QUEDA)
        dx = jogador.rect.centerx - self.rect.centerx
        dy = abs(jogador.rect.centery - self.rect.centery)
        if self.estado == "patrulha":
            self.vx = 0.9 * self.direcao
            if dy < 40 and abs(dx) < 320 and (dx > 0) == (self.direcao > 0):
                self.estado, self.timer = "preparando", 25
        elif self.estado == "preparando":
            self.vx = 0
            self.timer -= 1
            if self.timer <= 0:
                self.estado, self.timer = "investida", 70
        elif self.estado == "investida":
            self.vx = 5.5 * self.direcao
            self.timer -= 1
            if self.timer <= 0:
                self.estado, self.timer = "cansada", 50
        else:
            self.vx = 0
            self.timer -= 1
            if self.timer <= 0:
                self.estado = "patrulha"

        bateu = mover_e_colidir(self, solidos)
        if self.vx and self.no_chao and (bateu or beirada_a_frente(self, solidos)):
            self.direcao = -self.direcao
            if self.estado == "investida":
                self.estado, self.timer = "cansada", 50

    def desenhar(self, tela, cam):
        r = na_tela(self.rect, cam)
        if self.estado == "preparando":
            r = r.move((self.timer % 4) - 2, 0)
        if self.imagem:
            if self.vx:
                r = r.move(0, -abs(int(math.sin(self.tempo * 0.25) * 3)))
            imagem = pygame.transform.flip(self.imagem, self.direcao < 0, False)
            if self.piscar:
                imagem.fill((120, 120, 120), special_flags=pygame.BLEND_RGB_ADD)
            tela.blit(imagem, imagem.get_rect(midbottom=r.midbottom))
            lanca_x = r.centerx + self.direcao * 14
        else:
            cor = self.cor()
            escuro = (95, 102, 115)
            pygame.draw.rect(tela, escuro, (r.x + 6, r.bottom - 14, 10, 14))
            pygame.draw.rect(tela, escuro, (r.right - 16, r.bottom - 14, 10, 14))
            pygame.draw.rect(tela, cor, (r.x + 3, r.y + 14, r.w - 6, r.h - 26), border_radius=5)
            pygame.draw.rect(tela, cor, (r.x + 8, r.y, r.w - 16, 16), border_radius=6)
            pygame.draw.line(tela, PRETO, (r.x + 11, r.y + 7), (r.right - 11, r.y + 7), 3)
            pygame.draw.polygon(tela, (170, 40, 40), [(r.centerx - 4, r.y), (r.centerx + 4, r.y),
                                                      (r.centerx - self.direcao * 10, r.y - 10)])
            lanca_x = r.centerx + self.direcao * 22
        pygame.draw.line(tela, (120, 90, 60), (lanca_x, r.y + 30), (lanca_x + self.direcao * 14, r.y + 30), 4)
        pygame.draw.polygon(tela, (210, 210, 220), [(lanca_x + self.direcao * 14, r.y + 24),
                                                    (lanca_x + self.direcao * 26, r.y + 30),
                                                    (lanca_x + self.direcao * 14, r.y + 36)])
        if self.estado in ("preparando", "investida"):
            olho_y = r.y + (17 if self.imagem else 7)
            pygame.draw.circle(tela, (255, 60, 30), (r.centerx + self.direcao * 6, olho_y), 3)


class Golem(Inimigo):
    VIDA_MAX = 14
    COR = (120, 110, 100)

    def __init__(self, x, chao_y):
        super().__init__(x - 8, chao_y - 80, 64, 80)
        self.limite_esq = x - 11 * TILE
        self.limite_dir = x + 9 * TILE
        self.ativo = False
        self.espera = 90
        self.ataques = 0
        self.direcao = -1
        self.tempo = 0
        self.imagem = carregar_imagem("golem.png", (80, 80))

    def furioso(self):
        return self.vida <= self.VIDA_MAX // 2

    def atualizar(self, solidos, jogador, projeteis):
        super().atualizar(solidos, jogador, projeteis)
        self.tempo += 1
        dx = jogador.rect.centerx - self.rect.centerx
        dy = jogador.rect.centery - self.rect.centery
        if not self.ativo and abs(dx) < 520 and abs(dy) < 200:
            self.ativo = True
        self.vy = min(self.vy + GRAVIDADE, VEL_MAX_QUEDA)
        if self.ativo:
            self.direcao = 1 if dx > 0 else -1
            velocidade = 2.2 if self.furioso() else 1.2
            self.vx = self.direcao * velocidade if abs(dx) > 30 else 0
            self.espera -= 1
            if self.espera <= 0:
                self.ataques += 1
                if self.furioso() and self.ataques % 3 == 0 and self.no_chao:
                    self.vy = -14
                else:
                    vx = max(-7.0, min(7.0, dx / 55))
                    projeteis.append(Projetil(self.rect.centerx + self.direcao * 30, self.rect.y + 16,
                                              vx, "inimigo", vy=-8, gravidade=0.3, tipo="pedra"))
                self.espera = 65 if self.furioso() else 100
        else:
            self.vx = 0
        mover_e_colidir(self, solidos)
        if self.rect.left < self.limite_esq:
            self.rect.left = self.limite_esq
            self.x = self.rect.x
        if self.rect.right > self.limite_dir:
            self.rect.right = self.limite_dir
            self.x = self.rect.x

    def desenhar(self, tela, cam):
        r = na_tela(self.rect, cam)
        if self.imagem:
            imagem = pygame.transform.flip(self.imagem, self.direcao < 0, False)
            if self.piscar:
                imagem.fill((120, 120, 120), special_flags=pygame.BLEND_RGB_ADD)
            elif not self.ativo:
                imagem.fill((110, 110, 120), special_flags=pygame.BLEND_RGB_MULT)
            elif self.furioso():
                imagem.fill((255, 140, 130), special_flags=pygame.BLEND_RGB_MULT)
            passo = abs(int(math.sin(self.tempo * 0.15) * 4)) if self.vx else 0
            tela.blit(imagem, imagem.get_rect(midbottom=(r.centerx, r.bottom - passo)))
            return
        cor = self.cor()
        escuro = (85, 78, 72)
        passo = int(math.sin(self.tempo * 0.15) * 4) if self.vx else 0
        pygame.draw.rect(tela, escuro, (r.x + 8, r.bottom - 22 + passo, 18, 22 - passo), border_radius=4)
        pygame.draw.rect(tela, escuro, (r.right - 26, r.bottom - 22 - passo, 18, 22 + passo), border_radius=4)
        pygame.draw.rect(tela, cor, (r.x + 4, r.y + 22, r.w - 8, r.h - 40), border_radius=10)
        pygame.draw.rect(tela, cor, (r.x + 16, r.y + 2, r.w - 32, 26), border_radius=8)
        pygame.draw.rect(tela, escuro, (r.x - 6, r.y + 26, 14, 34), border_radius=6)
        pygame.draw.rect(tela, escuro, (r.right - 8, r.y + 26, 14, 34), border_radius=6)
        pygame.draw.line(tela, escuro, (r.x + 20, r.y + 40), (r.x + 34, r.y + 52), 2)
        pygame.draw.line(tela, escuro, (r.right - 18, r.y + 34), (r.right - 28, r.y + 48), 2)
        olhos = (255, 70, 40) if self.furioso() else (120, 230, 255)
        if not self.ativo:
            olhos = (60, 60, 60)
        pygame.draw.circle(tela, olhos, (r.centerx - 8 + self.direcao * 3, r.y + 14), 4)
        pygame.draw.circle(tela, olhos, (r.centerx + 8 + self.direcao * 3, r.y + 14), 4)
        pygame.draw.circle(tela, olhos, (r.centerx, r.y + 44), 6, 2)


# -- objetos --
class Pista:
    def __init__(self, centro_x, centro_y, trancada=False):
        self.rect = pygame.Rect(0, 0, 28, 28)
        self.rect.center = (centro_x, centro_y)
        self.tempo = 0
        self.coletada = False
        self.trancada = trancada
        self.bau = trancada
        self.imagem = carregar_imagem("pista.png", (28, 28))
        self.imagem_bau = carregar_imagem("bau.png", (40, 32))
        self.imagem_bau_aberto = carregar_imagem("bau_aberto.png", (40, 32))

    def atualizar(self):
        self.tempo += 1

    def desenhar(self, tela, cam):
        if self.bau:
            self.desenhar_bau(tela, cam)
            if self.trancada or self.coletada:
                return
        if self.coletada:
            return
        flutua = math.sin(self.tempo * 0.08) * 5
        r = na_tela(self.rect, cam).move(0, flutua)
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

    def desenhar_bau(self, tela, cam):
        r = pygame.Rect(0, 0, 40, 32)
        r.midbottom = (self.rect.centerx, self.rect.centery + 24)
        r = na_tela(r, cam)
        imagem = self.imagem_bau if self.trancada else self.imagem_bau_aberto
        if imagem:
            tela.blit(imagem, r)
            return
        madeira, ferro = (120, 75, 40), (190, 160, 80)
        pygame.draw.rect(tela, madeira, (r.x, r.y + 12, r.w, r.h - 12), border_radius=3)
        if self.trancada:
            pygame.draw.rect(tela, (140, 90, 50), (r.x, r.y, r.w, 14), border_top_left_radius=10,
                             border_top_right_radius=10)
            pygame.draw.rect(tela, ferro, (r.centerx - 5, r.y + 9, 10, 12), border_radius=2)
            pygame.draw.circle(tela, PRETO, (r.centerx, r.y + 14), 2)
        else:
            pygame.draw.rect(tela, (140, 90, 50), (r.x, r.y - 6, r.w, 8), border_radius=3)
            pygame.draw.rect(tela, (40, 25, 15), (r.x + 3, r.y + 12, r.w - 6, 6))
        pygame.draw.line(tela, ferro, (r.x + 6, r.y + 12), (r.x + 6, r.bottom), 3)
        pygame.draw.line(tela, ferro, (r.right - 7, r.y + 12), (r.right - 7, r.bottom), 3)


class Porta:
    def __init__(self, x, chao_y):
        self.rect = pygame.Rect(x, chao_y - 2 * TILE, TILE, 2 * TILE)
        self.aberta = False
        self.imagem = carregar_imagem("porta.png", (TILE, 2 * TILE))

    def desenhar(self, tela, cam):
        r = na_tela(self.rect, cam)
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
        if not self.aberta:
            pygame.draw.circle(tela, (170, 60, 220), r.center, 12, 3)
            pygame.draw.line(tela, (170, 60, 220), (r.centerx - 8, r.centery - 8), (r.centerx + 8, r.centery + 8), 3)
            pygame.draw.line(tela, (170, 60, 220), (r.centerx + 8, r.centery - 8), (r.centerx - 8, r.centery + 8), 3)
