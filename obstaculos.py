import math
import random

import pygame

from config import *
from entidades import na_tela
from recursos import carregar_imagem

_cache_brilhos = {}


def brilho(raio, cor):
    chave = (raio, cor)
    if chave not in _cache_brilhos:
        superficie = pygame.Surface((raio * 2, raio * 2))
        for i in range(raio, 0, -2):
            intensidade = (1 - i / raio) ** 1.5
            pygame.draw.circle(superficie, tuple(int(c * intensidade) for c in cor), (raio, raio), i)
        _cache_brilhos[chave] = superficie
    return _cache_brilhos[chave]


def desenhar_brilho(tela, centro, raio, cor):
    imagem = brilho(raio, cor)
    tela.blit(imagem, (centro[0] - raio, centro[1] - raio), special_flags=pygame.BLEND_RGB_ADD)


# -- plataformas --
class PlataformaMovel:
    def __init__(self, x, y, blocos, eixo):
        self.base_x, self.base_y = x, y
        self.rect = pygame.Rect(x, y, blocos * TILE, TILE // 2)
        self.eixo = eixo
        self.tempo = 0
        self.dx = self.dy = 0
        self.imagem = carregar_imagem("plataforma.png", (TILE, TILE // 2))

    def atualizar(self):
        self.tempo += 1
        deslocamento = (1 - math.cos(self.tempo * 0.012)) / 2 * ALCANCE_PLATAFORMA
        x, y = self.base_x, self.base_y
        if self.eixo == "H":
            x += deslocamento
        else:
            y -= deslocamento
        novo_x, novo_y = round(x), round(y)
        self.dx, self.dy = novo_x - self.rect.x, novo_y - self.rect.y
        self.rect.topleft = (novo_x, novo_y)

    def desenhar(self, tela, cam):
        r = na_tela(self.rect, cam)
        desenhar_brilho(tela, (r.centerx, r.bottom), r.w // 2 + 10, (60, 50, 120))
        for i in range(r.w // TILE):
            pedaco = pygame.Rect(r.x + i * TILE, r.y, TILE, r.h)
            if self.imagem:
                tela.blit(self.imagem, pedaco)
                continue
            pygame.draw.rect(tela, (120, 40, 50), pedaco, border_radius=4)
            pygame.draw.rect(tela, (235, 225, 195), (pedaco.x + 3, pedaco.y + 4, pedaco.w - 6, pedaco.h - 10))
            pygame.draw.rect(tela, (90, 25, 35), pedaco, 2, border_radius=4)
            for linha in range(3):
                y = pedaco.y + 7 + linha * 4
                pygame.draw.line(tela, (190, 180, 150), (pedaco.x + 6, y), (pedaco.right - 6, y))


class PlataformaFragil:
    def __init__(self, x, y):
        self.origem = pygame.Rect(x, y, TILE, TILE)
        self.rect = self.origem.copy()
        self.estado = "firme"
        self.timer = 0
        self.vy = 0.0
        self.imagem = carregar_imagem("bloco_fragil.png", (TILE, TILE))

    def solida(self):
        return self.estado in ("firme", "tremendo")

    def pisar(self):
        self.estado, self.timer = "tremendo", 30

    def atualizar(self, jogador):
        if self.estado == "tremendo":
            self.timer -= 1
            if self.timer <= 0:
                self.estado, self.vy = "caindo", 0.0
        elif self.estado == "caindo":
            self.vy += 0.6
            self.rect.y += round(self.vy)
            if self.rect.top > self.origem.top + 6 * TILE:
                self.estado, self.timer = "sumida", 200
        elif self.estado == "sumida":
            self.timer -= 1
            if self.timer <= 0 and not jogador.rect.colliderect(self.origem):
                self.estado = "firme"
                self.rect = self.origem.copy()

    def desenhar(self, tela, cam):
        if self.estado == "sumida":
            return
        r = na_tela(self.rect, cam)
        if self.estado == "tremendo":
            r = r.move(random.randint(-2, 2), 0)
        if self.imagem:
            tela.blit(self.imagem, r)
            return
        pygame.draw.rect(tela, (150, 125, 95), r)
        pygame.draw.rect(tela, (95, 75, 55), r, 2)
        pygame.draw.lines(tela, (70, 55, 40), False,
                          [(r.x + 8, r.y + 2), (r.x + 20, r.y + 18), (r.x + 14, r.y + 30), (r.x + 26, r.bottom - 2)], 2)
        pygame.draw.lines(tela, (70, 55, 40), False,
                          [(r.right - 6, r.y + 6), (r.right - 18, r.y + 22), (r.right - 10, r.y + 34)], 2)


class Mola:
    def __init__(self, x, chao_y):
        self.rect = pygame.Rect(x + 4, chao_y - 18, TILE - 8, 18)
        self.comprimida = 0
        self.tempo = 0
        self.imagem = carregar_imagem("mola.png", (TILE - 8, 18))

    def atualizar(self):
        self.tempo += 1
        if self.comprimida:
            self.comprimida -= 1

    def desenhar(self, tela, cam):
        r = na_tela(self.rect, cam)
        pulso = (math.sin(self.tempo * 0.1) + 1) / 2
        desenhar_brilho(tela, r.center, 34, (40, int(60 + 60 * pulso), 90))
        if self.comprimida:
            r = pygame.Rect(r.x, r.y + 8, r.w, r.h - 8)
        if self.imagem:
            tela.blit(pygame.transform.scale(self.imagem, r.size), r)
            return
        pygame.draw.rect(tela, (70, 70, 95), r, border_radius=6)
        pygame.draw.rect(tela, COR_CRISTAL, r, 2, border_radius=6)
        cx, cy = r.center
        pygame.draw.polygon(tela, COR_CRISTAL, [(cx, cy - 6), (cx + 8, cy + 3), (cx - 8, cy + 3)], 2)


# -- itens --
class Cristal:
    def __init__(self, centro_x, centro_y):
        self.rect = pygame.Rect(0, 0, 18, 22)
        self.rect.center = (centro_x, centro_y)
        self.tempo = random.randint(0, 100)
        self.coletado = False
        self.imagem = carregar_imagem("cristal.png", (18, 22))

    def desenhar(self, tela, cam, tempo):
        if self.coletado:
            return
        r = na_tela(self.rect, cam).move(0, math.sin((tempo + self.tempo) * 0.07) * 3)
        desenhar_brilho(tela, r.center, 18, (30, 90, 80))
        if self.imagem:
            tela.blit(self.imagem, r)
            return
        cx, cy = r.center
        pontos = [(cx, r.y), (r.right, cy), (cx, r.bottom), (r.x, cy)]
        pygame.draw.polygon(tela, COR_CRISTAL, pontos)
        pygame.draw.polygon(tela, (40, 140, 130), pontos, 2)
        if (tempo + self.tempo) % 90 < 10:
            pygame.draw.line(tela, BRANCO, (cx - 3, cy - 5), (cx + 1, cy - 9), 2)


class Vela:
    def __init__(self, x, chao_y):
        self.rect = pygame.Rect(x + 14, chao_y - 40, 20, 40)
        self.ponto = (x + (TILE - 32) // 2, chao_y - 44)
        self.acesa = False
        self.imagem = carregar_imagem("vela.png", (20, 40))
        self.imagem_acesa = carregar_imagem("vela_acesa.png", (20, 40))

    def desenhar(self, tela, cam, tempo):
        r = na_tela(self.rect, cam)
        imagem = self.imagem_acesa if self.acesa else self.imagem
        if self.acesa:
            desenhar_brilho(tela, (r.centerx, r.y + 6), 60, (90, 70, 20))
        if imagem:
            tela.blit(imagem, r)
            return
        pygame.draw.rect(tela, (120, 110, 100), (r.x - 4, r.bottom - 6, r.w + 8, 6), border_radius=2)
        pygame.draw.rect(tela, (235, 225, 200), (r.x + 4, r.y + 14, r.w - 8, r.h - 20), border_radius=3)
        pygame.draw.line(tela, (40, 30, 20), (r.centerx, r.y + 14), (r.centerx, r.y + 9), 2)
        if self.acesa:
            balanco = math.sin(tempo * 0.3) * 2
            pygame.draw.polygon(tela, (255, 170, 40), [(r.centerx - 5, r.y + 10), (r.centerx + 5, r.y + 10),
                                                       (r.centerx + balanco, r.y - 6)])
            pygame.draw.circle(tela, (255, 240, 160), (r.centerx, r.y + 6), 3)


class Chave:
    def __init__(self, centro_x, centro_y):
        self.rect = pygame.Rect(0, 0, 30, 16)
        self.rect.center = (centro_x, centro_y)
        self.coletada = False
        self.imagem = carregar_imagem("chave.png", (28, 20))

    def desenhar(self, tela, cam, tempo):
        if self.coletada:
            return
        r = na_tela(self.rect, cam).move(0, math.sin(tempo * 0.08) * 4)
        desenhar_brilho(tela, r.center, 30, (90, 75, 20))
        if self.imagem:
            tela.blit(self.imagem, self.imagem.get_rect(center=r.center))
            return
        desenhar_icone_chave(tela, r.x, r.y, DOURADO)


def desenhar_icone_chave(tela, x, y, cor):
    pygame.draw.circle(tela, cor, (x + 7, y + 8), 7, 3)
    pygame.draw.line(tela, cor, (x + 13, y + 8), (x + 30, y + 8), 3)
    pygame.draw.line(tela, cor, (x + 24, y + 8), (x + 24, y + 14), 3)
    pygame.draw.line(tela, cor, (x + 29, y + 8), (x + 29, y + 13), 3)


# -- mecanismos --
class Alavanca:
    def __init__(self, x, chao_y):
        self.rect = pygame.Rect(x + 8, chao_y - 36, 32, 36)
        self.puxada = False
        self.imagem = carregar_imagem("alavanca.png", (32, 36))
        self.imagem_puxada = carregar_imagem("alavanca_puxada.png", (32, 36))

    def desenhar(self, tela, cam):
        r = na_tela(self.rect, cam)
        imagem = self.imagem_puxada if self.puxada else self.imagem
        if imagem:
            tela.blit(imagem, r)
            return
        pygame.draw.rect(tela, (90, 85, 100), (r.x, r.bottom - 10, r.w, 10), border_radius=3)
        base = (r.centerx, r.bottom - 8)
        ponta = (r.right - 4, r.y + 6) if self.puxada else (r.x + 4, r.y + 6)
        pygame.draw.line(tela, (130, 95, 60), base, ponta, 4)
        pygame.draw.circle(tela, VERMELHO if not self.puxada else (90, 200, 90), ponta, 6)


class Grade:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, TILE, TILE)
        self.aberta = False
        self.subida = 0
        self.imagem = carregar_imagem("grade.png", (TILE, TILE))

    def abrir(self):
        self.aberta = True

    def atualizar(self):
        if self.aberta and self.subida < TILE:
            self.subida += 2

    def desenhar(self, tela, cam):
        if self.subida >= TILE:
            return
        r = na_tela(self.rect, cam)
        area = pygame.Rect(r.x, r.y, r.w, r.h - self.subida)
        if self.imagem:
            tela.blit(self.imagem, area, pygame.Rect(0, self.subida, TILE, TILE - self.subida))
            return
        cor = (110, 110, 125)
        for i in range(4):
            x = area.x + 6 + i * 12
            pygame.draw.line(tela, cor, (x, area.y), (x, area.bottom), 4)
        pygame.draw.line(tela, cor, (area.x, area.y + area.h // 2), (area.right, area.y + area.h // 2), 3)


# -- perigos --
class JatoFogo:
    CICLO = 180

    def __init__(self, x, chao_y, atraso):
        self.base = pygame.Rect(x + 8, chao_y - 12, TILE - 16, 12)
        altura = int(2.5 * TILE)
        self.chama = pygame.Rect(x + 12, chao_y - 12 - altura, TILE - 24, altura)
        self.tempo = atraso % self.CICLO

    def atualizar(self):
        self.tempo = (self.tempo + 1) % self.CICLO
        return self.tempo == 110

    def avisando(self):
        return 90 <= self.tempo < 110

    def ativo(self):
        return self.tempo >= 110

    def desenhar(self, tela, cam):
        b = na_tela(self.base, cam)
        pygame.draw.rect(tela, (70, 60, 60), b, border_radius=3)
        pygame.draw.rect(tela, (40, 30, 30), (b.x + 6, b.y, b.w - 12, 4))
        if self.avisando():
            for _ in range(3):
                x = b.centerx + random.randint(-8, 8)
                pygame.draw.circle(tela, COR_FOGO, (x, b.y - random.randint(2, 14)), random.randint(2, 4))
        elif self.ativo():
            c = na_tela(self.chama, cam)
            desenhar_brilho(tela, (c.centerx, c.centery), 70, (120, 50, 10))
            passos = 9
            for camada, cor, escala in ((0, (220, 60, 20), 1.0), (1, (255, 150, 40), 0.7), (2, (255, 235, 150), 0.4)):
                for i in range(passos):
                    t = i / (passos - 1)
                    y = c.bottom - t * c.h + random.randint(-3, 3)
                    raio = max(2, int((c.w * 0.75) * (1 - t * 0.7) * escala))
                    x = c.centerx + random.randint(-3, 3)
                    pygame.draw.circle(tela, cor, (x, int(y)), raio)


class Estalactite:
    def __init__(self, x, teto_y):
        self.origem = pygame.Rect(x + 12, teto_y, 24, 40)
        self.rect = self.origem.copy()
        self.estado = "presa"
        self.timer = 0
        self.vy = 0.0
        self.imagem = carregar_imagem("estalactite.png", (24, 40))

    def perigosa(self):
        return self.estado == "caindo"

    def quebrar(self):
        self.estado, self.timer = "quebrada", 240

    def atualizar(self, jogador, solidos):
        if self.estado == "presa":
            if abs(jogador.rect.centerx - self.rect.centerx) < 70 and jogador.rect.top > self.rect.bottom:
                self.estado, self.timer = "tremendo", 25
        elif self.estado == "tremendo":
            self.timer -= 1
            if self.timer <= 0:
                self.estado, self.vy = "caindo", 0.0
        elif self.estado == "caindo":
            self.vy = min(self.vy + 0.7, 16)
            self.rect.y += round(self.vy)
            if self.rect.top > self.origem.bottom and self.rect.collidelist(solidos) != -1:
                self.quebrar()
                return True
        elif self.estado == "quebrada":
            self.timer -= 1
            if self.timer <= 0:
                self.estado = "presa"
                self.rect = self.origem.copy()
        return False

    def desenhar(self, tela, cam):
        if self.estado == "quebrada":
            return
        r = na_tela(self.rect, cam)
        if self.estado == "tremendo":
            r = r.move(random.randint(-2, 2), 0)
        if self.imagem:
            tela.blit(self.imagem, r)
            return
        pygame.draw.polygon(tela, (120, 125, 140), [(r.x, r.y), (r.right, r.y), (r.centerx, r.bottom)])
        pygame.draw.polygon(tela, (165, 170, 185), [(r.x + 4, r.y), (r.centerx, r.y), (r.centerx, r.bottom - 6)])


class Lava:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y + 14, TILE, TILE - 14)

    def desenhar(self, tela, cam, tempo):
        r = na_tela(self.rect, cam)
        pontos = [(r.x, r.bottom)]
        for i in range(7):
            x = r.x + i * r.w / 6
            pontos.append((x, r.y + math.sin((tempo + x) * 0.08) * 4))
        pontos.append((r.right, r.bottom))
        pygame.draw.polygon(tela, (200, 50, 10), pontos)
        pygame.draw.rect(tela, (150, 30, 10), (r.x, r.y + 16, r.w, r.h - 16))
        pygame.draw.lines(tela, (255, 200, 80), False, pontos[1:-1], 3)
        desenhar_brilho(tela, (r.centerx, r.y), 50, (90, 30, 5))


class Tocha:
    def __init__(self, x, y):
        self.x, self.y = x + TILE // 2, y + TILE // 2
        self.fase = random.random() * 10

    def desenhar(self, tela, cam, tempo):
        x, y = self.x - cam[0], self.y - cam[1]
        if x < -80 or x > LARGURA + 80:
            return
        oscila = math.sin(tempo * 0.2 + self.fase) * 3
        desenhar_brilho(tela, (x, y - 8), int(80 + oscila * 2), (110, 60, 15))
        pygame.draw.rect(tela, (70, 55, 45), (x - 4, y, 8, 18))
        pygame.draw.rect(tela, (100, 80, 60), (x - 8, y - 2, 16, 5), border_radius=2)
        pygame.draw.polygon(tela, (240, 110, 30), [(x - 7, y - 2), (x + 7, y - 2), (x + oscila, y - 22)])
        pygame.draw.polygon(tela, (255, 220, 120), [(x - 3, y - 2), (x + 3, y - 2), (x + oscila / 2, y - 12)])
