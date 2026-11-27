"""Carregamento de imagens e sons usando caminhos RELATIVOS à pasta do jogo.

Funciona tanto rodando o main.py quanto o .exe gerado pelo PyInstaller:
no .exe, as pastas "imagens" e "sons" devem ficar ao lado do executável.
Se um arquivo não existir, o jogo continua funcionando com desenhos/sem som.
"""
import os
import sys

import pygame


def pasta_base():
    if getattr(sys, "frozen", False):          # rodando como .exe
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def caminho_recurso(*partes):
    return os.path.join(pasta_base(), *partes)


_cache_imagens = {}


def carregar_imagem(nome, tamanho=None):
    """Retorna a imagem de imagens/<nome> ou None se ela não existir."""
    chave = (nome, tamanho)
    if chave not in _cache_imagens:
        caminho = caminho_recurso("imagens", nome)
        imagem = None
        if os.path.exists(caminho):
            imagem = pygame.image.load(caminho).convert_alpha()
            if tamanho:
                imagem = pygame.transform.scale(imagem, tamanho)
        _cache_imagens[chave] = imagem
    return _cache_imagens[chave]


class Sons:
    ARQUIVOS = {
        "pulo": "pulo.wav",
        "feitico": "feitico.wav",
        "dano": "dano.wav",
        "pista": "pista.wav",
        "inimigo": "inimigo.wav",
        "vitoria": "vitoria.wav",
        "derrota": "derrota.wav",
    }

    def __init__(self):
        self.efeitos = {}
        self.ativo = pygame.mixer.get_init() is not None
        if not self.ativo:
            return
        for chave, arquivo in self.ARQUIVOS.items():
            caminho = caminho_recurso("sons", arquivo)
            if os.path.exists(caminho):
                self.efeitos[chave] = pygame.mixer.Sound(caminho)
                self.efeitos[chave].set_volume(0.5)

    def tocar(self, chave):
        som = self.efeitos.get(chave)
        if som:
            som.play()

    def tocar_musica(self, arquivo="musica.ogg", volume=0.35):
        caminho = caminho_recurso("sons", arquivo)
        if self.ativo and os.path.exists(caminho):
            pygame.mixer.music.load(caminho)
            pygame.mixer.music.set_volume(volume)
            pygame.mixer.music.play(-1)
