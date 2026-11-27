"""O Feitiço Roubado - demo de jogo 2D feito em Python com Pygame.

Estados do jogo:
    menu -> historia -> jogando (3 salas) -> acusacao -> vitoria / derrota
    Durante o jogo: "pista" (mostra a pista encontrada) e "pausa".
"""
import random

import pygame

from config import *
from entidades import Jogador
from fases import Fase, TOTAL_FASES
from misterio import SUSPEITOS, Misterio, ficha
from recursos import Sons, carregar_imagem

HISTORIA = (
    "Na véspera da coroação do jovem rei Theodric, o Grimório das Sete Chamas foi roubado da Academia Arcana de Valdris."
    " Sem ele, o feitiço que protege o reino se desfaz ao amanhecer.",
    
    "Você, aprendiz de mago e investigador da Ordem, deve vasculhar a Biblioteca, a Masmorra e a Torre em busca de pistas."
    " Depois, acuse o traidor diante do Conselho.",
    "Cinco suspeitos. Uma noite. Nenhum erro permitido.",
)

CONTROLES = [
    ("Setas  /  A  D", "Mover"),
    ("Espaço", "Pular"),
    ("Z", "Lançar feitiço"),
    ("E", "Examinar pista / abrir porta"),
    ("ESC", "Pausar"),
]


class Jogo:
    def __init__(self):
        pygame.init()
        try:
            pygame.mixer.init()
        except pygame.error:
            pass  # PC sem som: o jogo roda mudo
        self.tela = pygame.display.set_mode((LARGURA, ALTURA))
        pygame.display.set_caption(TITULO)
        self.relogio = pygame.time.Clock()
        self.fonte_titulo = pygame.font.SysFont(FONTE, 60, bold=True)
        self.fonte_grande = pygame.font.SysFont(FONTE, 34, bold=True)
        self.fonte = pygame.font.SysFont(FONTE, 22)
        self.fonte_pequena = pygame.font.SysFont(FONTE, 17)
        self.fonte_negrito = pygame.font.SysFont(FONTE, 18, bold=True)
        self.fonte_mini = pygame.font.SysFont(FONTE, 15)
        self.fonte_mini_negrito = pygame.font.SysFont(FONTE, 15, bold=True)
        self.sons = Sons()
        self.sons.tocar_musica()

        self.estado = "menu"
        self.rodando = True
        self.fundo_menu = self.criar_fundo_menu()
        self.particulas = [self.nova_particula(True) for _ in range(70)]
        self.efeitos = []      # faíscas quando um inimigo é derrotado
        self.camera_x = 0

    # ------------------------------------------------------------ partida
    def novo_jogo(self):
        self.misterio = Misterio()
        self.tempo_restante = TEMPO_TOTAL
        self.jogador = Jogador(0, 0)
        self.selecionado = 0
        self.motivo = ""
        self.carregar_fase(0)

    def carregar_fase(self, indice):
        self.indice_fase = indice
        self.fase = Fase(indice)
        self.jogador.reposicionar(*self.fase.inicio)
        self.projeteis = []
        self.efeitos = []
        self.aviso, self.tempo_aviso = "", 0
        self.tempo_titulo_sala = 150

    def proxima_sala(self):
        if self.indice_fase + 1 >= TOTAL_FASES:
            self.estado = "acusacao"
        else:
            self.carregar_fase(self.indice_fase + 1)

    def interagir(self):
        jogador = self.jogador.rect
        pista, porta = self.fase.pista, self.fase.porta
        if not pista.coletada and jogador.colliderect(pista.rect.inflate(40, 40)):
            pista.coletada = True
            porta.aberta = True
            self.misterio.registrar(self.indice_fase)
            self.texto_pista = self.misterio.texto_pista(self.indice_fase, self.fase.lugar)
            self.sons.tocar("pista")
            self.estado = "pista"
        elif jogador.colliderect(porta.rect):
            if porta.aberta:
                self.proxima_sala()
            else:
                self.mostrar_aviso("A porta está selada por magia. Encontre a pista desta sala!")

    def mostrar_aviso(self, texto):
        self.aviso, self.tempo_aviso = texto, 180

    def ferir_jogador(self, origem_x):
        if self.jogador.sofrer_dano(origem_x):
            self.sons.tocar("dano")

    def acusar(self):
        acusado = SUSPEITOS[self.selecionado]
        if self.misterio.acusar(acusado):
            self.fim_de_jogo(True, f"{acusado['nome']} confessou o roubo! O Grimório das Sete "
                                   "Chamas voltou à Academia e o reino está protegido.")
        else:
            culpado = self.misterio.culpado["nome"]
            self.fim_de_jogo(False, f"Você acusou {acusado['nome']} injustamente... O verdadeiro "
                                    f"culpado era {culpado}, que fugiu com o grimório.")

    def fim_de_jogo(self, venceu, motivo):
        self.estado = "vitoria" if venceu else "derrota"
        self.motivo = motivo
        self.sons.tocar("vitoria" if venceu else "derrota")

    # ------------------------------------------------------------ laço principal
    def executar(self):
        while self.rodando:
            dt = self.relogio.tick(FPS) / 1000
            self.tratar_eventos()
            self.atualizar(dt)
            self.desenhar()
            pygame.display.flip()
        pygame.quit()

    def tratar_eventos(self):
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self.rodando = False
            elif evento.type == pygame.KEYDOWN:
                self.tecla_pressionada(evento.key)
            elif evento.type == pygame.KEYUP and self.estado == "jogando":
                if evento.key in (pygame.K_SPACE, pygame.K_w, pygame.K_UP):
                    self.jogador.soltar_pulo()

    def tecla_pressionada(self, tecla):
        confirmar = tecla in (pygame.K_RETURN, pygame.K_KP_ENTER)
        if self.estado == "menu":
            if confirmar:
                self.novo_jogo()
                self.estado = "historia"
            elif tecla == pygame.K_ESCAPE:
                self.rodando = False

        elif self.estado == "historia":
            if confirmar:
                self.estado = "jogando"

        elif self.estado == "jogando":
            if tecla == pygame.K_ESCAPE:
                self.estado = "pausa"
            elif tecla in (pygame.K_SPACE, pygame.K_w, pygame.K_UP):
                if self.jogador.pular():
                    self.sons.tocar("pulo")
            elif tecla == pygame.K_z:
                feitico = self.jogador.lancar_feitico()
                if feitico:
                    self.projeteis.append(feitico)
                    self.sons.tocar("feitico")
            elif tecla == pygame.K_e:
                self.interagir()

        elif self.estado == "pista":
            if confirmar or tecla == pygame.K_e:
                self.estado = "jogando"

        elif self.estado == "pausa":
            if tecla == pygame.K_ESCAPE:
                self.estado = "jogando"
            elif tecla == pygame.K_m:
                self.estado = "menu"

        elif self.estado == "acusacao":
            if tecla in (pygame.K_LEFT, pygame.K_a):
                self.selecionado = (self.selecionado - 1) % len(SUSPEITOS)
            elif tecla in (pygame.K_RIGHT, pygame.K_d):
                self.selecionado = (self.selecionado + 1) % len(SUSPEITOS)
            elif confirmar:
                self.acusar()

        elif self.estado in ("vitoria", "derrota"):
            if confirmar:
                self.estado = "menu"
            elif tecla == pygame.K_ESCAPE:
                self.rodando = False

    # ------------------------------------------------------------ atualização
    def atualizar(self, dt):
        for p in self.particulas:
            p["y"] -= p["vel"]
            if p["y"] < -5:
                p.update(self.nova_particula(False))
        if self.estado == "jogando":
            self.atualizar_jogo(dt)

    def atualizar_jogo(self, dt):
        self.tempo_restante -= dt
        if self.tempo_restante <= 0:
            self.tempo_restante = 0
            self.fim_de_jogo(False, "O sol nasceu... O feitiço de proteção se desfez e o "
                                    "ladrão escapou com o grimório.")
            return

        fase, jogador = self.fase, self.jogador
        jogador.atualizar(pygame.key.get_pressed(), fase.solidos)

        if jogador.rect.top > ALTURA:     # caiu num abismo
            jogador.vidas -= 1
            self.sons.tocar("dano")
            jogador.reposicionar(*fase.inicio)
            jogador.invencivel = FRAMES_INVENCIVEL

        for inimigo in fase.inimigos:
            inimigo.atualizar(fase.solidos, jogador, self.projeteis)
        for projetil in self.projeteis:
            projetil.atualizar(fase.solidos)
        self.verificar_colisoes()
        self.projeteis = [p for p in self.projeteis if p.ativo]
        fase.inimigos = [i for i in fase.inimigos if i.vida > 0]
        fase.pista.atualizar()

        for e in self.efeitos:
            e["x"] += e["vx"]
            e["y"] += e["vy"]
            e["vy"] += 0.2
            e["vida"] -= 1
        self.efeitos = [e for e in self.efeitos if e["vida"] > 0]

        if self.tempo_aviso > 0:
            self.tempo_aviso -= 1
        if self.tempo_titulo_sala > 0:
            self.tempo_titulo_sala -= 1

        alvo = jogador.rect.centerx - LARGURA // 2
        self.camera_x = max(0, min(alvo, fase.largura_px - LARGURA))

        if jogador.vidas <= 0:
            self.fim_de_jogo(False, "Suas forças se esgotaram. O ladrão escapou com o grimório.")

    def verificar_colisoes(self):
        jogador = self.jogador
        for projetil in self.projeteis:
            if not projetil.ativo:
                continue
            if projetil.dono == "jogador":
                for inimigo in self.fase.inimigos:
                    if inimigo.vida > 0 and projetil.rect.colliderect(inimigo.rect):
                        projetil.ativo = False
                        inimigo.levar_dano()
                        if inimigo.vida <= 0:
                            self.explosao(inimigo.rect.center, inimigo.COR)
                            self.sons.tocar("inimigo")
                        break
            elif projetil.rect.colliderect(jogador.rect):
                projetil.ativo = False
                self.ferir_jogador(projetil.rect.centerx)

        for inimigo in self.fase.inimigos:
            if inimigo.vida > 0 and jogador.rect.colliderect(inimigo.rect):
                self.ferir_jogador(inimigo.rect.centerx)
        for espinho in self.fase.espinhos:
            if jogador.rect.colliderect(espinho):
                self.ferir_jogador(jogador.rect.centerx + jogador.direcao * 10)

    def explosao(self, centro, cor):
        for _ in range(18):
            self.efeitos.append({"x": centro[0], "y": centro[1], "vida": 30, "cor": cor,
                                 "vx": random.uniform(-3, 3), "vy": random.uniform(-4, 1)})

    def nova_particula(self, aleatoria):
        return {"x": random.randint(0, LARGURA),
                "y": random.randint(0, ALTURA) if aleatoria else ALTURA + 5,
                "vel": random.uniform(0.3, 1.2), "raio": random.choice((1, 1, 2, 3)),
                "cor": random.choice((DOURADO, COR_FEITICO, (200, 160, 255)))}

    # ------------------------------------------------------------ desenho: utilidades
    def escrever(self, texto, fonte, cor, pos, centro=True):
        superficie = fonte.render(texto, True, cor)
        ret = superficie.get_rect(center=pos) if centro else superficie.get_rect(topleft=pos)
        self.tela.blit(fonte.render(texto, True, PRETO), ret.move(2, 2))
        self.tela.blit(superficie, ret)
        return ret

    def escrever_paragrafo(self, texto, fonte, cor, centro_x, y, largura_max, espaco=6):
        palavras, linhas, atual = texto.split(), [], ""
        for palavra in palavras:
            teste = f"{atual} {palavra}".strip()
            if fonte.size(teste)[0] <= largura_max:
                atual = teste
            else:
                linhas.append(atual)
                atual = palavra
        linhas.append(atual)
        for linha in linhas:
            self.escrever(linha, fonte, cor, (centro_x, y))
            y += fonte.get_height() + espaco
        return y

    def painel(self, ret, borda=DOURADO, alpha=210):
        fundo = pygame.Surface(ret.size, pygame.SRCALPHA)
        pygame.draw.rect(fundo, (16, 12, 32, alpha), fundo.get_rect(), border_radius=10)
        self.tela.blit(fundo, ret.topleft)
        pygame.draw.rect(self.tela, borda, ret, 2, border_radius=10)

    def escurecer(self, alpha=160):
        camada = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
        camada.fill((0, 0, 0, alpha))
        self.tela.blit(camada, (0, 0))

    def criar_fundo_menu(self):
        imagem = carregar_imagem("fundo_menu.png", (LARGURA, ALTURA))
        if imagem:
            return imagem
        fundo = pygame.Surface((LARGURA, ALTURA))
        for y in range(ALTURA):
            t = y / ALTURA
            fundo.fill((int(12 + 30 * t), int(10 + 14 * t), int(35 + 40 * t)), (0, y, LARGURA, 1))
        # silhueta da academia
        cor = (8, 6, 20)
        pygame.draw.rect(fundo, cor, (0, ALTURA - 70, LARGURA, 70))
        for x, larg, alt in ((60, 70, 220), (180, 120, 160), (380, 200, 120), (640, 110, 190), (800, 80, 260)):
            pygame.draw.rect(fundo, cor, (x, ALTURA - 70 - alt, larg, alt))
            pygame.draw.polygon(fundo, cor, [(x - 10, ALTURA - 70 - alt), (x + larg + 10, ALTURA - 70 - alt),
                                             (x + larg // 2, ALTURA - 130 - alt)])
            pygame.draw.rect(fundo, (230, 190, 90), (x + larg // 2 - 6, ALTURA - 40 - alt, 12, 18))
        pygame.draw.circle(fundo, (235, 235, 210), (860, 70), 34)
        return fundo

    def desenhar_fundo_magico(self):
        self.tela.blit(self.fundo_menu, (0, 0))
        for p in self.particulas:
            pygame.draw.circle(self.tela, p["cor"], (int(p["x"]), int(p["y"])), p["raio"])

    def desenhar_coracao(self, x, y, cheio):
        cor = VERMELHO if cheio else (70, 50, 60)
        pygame.draw.circle(self.tela, cor, (x - 5, y - 3), 6)
        pygame.draw.circle(self.tela, cor, (x + 5, y - 3), 6)
        pygame.draw.polygon(self.tela, cor, [(x - 11, y - 1), (x + 11, y - 1), (x, y + 11)])

    # ------------------------------------------------------------ desenho: telas
    def desenhar(self):
        telas = {
            "menu": self.desenhar_menu,
            "historia": self.desenhar_historia,
            "jogando": self.desenhar_jogo,
            "pista": self.desenhar_pista,
            "pausa": self.desenhar_pausa,
            "acusacao": self.desenhar_acusacao,
            "vitoria": self.desenhar_final,
            "derrota": self.desenhar_final,
        }
        telas[self.estado]()

    def desenhar_menu(self):
        self.desenhar_fundo_magico()
        self.escrever(TITULO, self.fonte_titulo, DOURADO, (LARGURA // 2, 80))
        self.escrever("Um mistério na Academia Arcana de Valdris", self.fonte, COR_TEXTO, (LARGURA // 2, 130))
        if (pygame.time.get_ticks() // 500) % 2 == 0:
            self.escrever("Pressione ENTER para iniciar a investigação", self.fonte, BRANCO, (LARGURA // 2, 182))

        painel = pygame.Rect(0, 0, 520, 230)
        painel.center = (LARGURA // 2, 340)
        self.painel(painel)
        self.escrever("CONTROLES", self.fonte_negrito, DOURADO, (painel.centerx, painel.y + 24))
        for i, (tecla, acao) in enumerate(CONTROLES):
            y = painel.y + 50 + i * 34
            self.escrever(tecla, self.fonte_negrito, DOURADO, (painel.x + 40, y), centro=False)
            self.escrever(acao, self.fonte, COR_TEXTO, (painel.x + 230, y - 2), centro=False)
        self.escrever("ESC - Sair do jogo", self.fonte_pequena, COR_TEXTO, (LARGURA // 2, ALTURA - 26))

    def desenhar_historia(self):
        self.desenhar_fundo_magico()
        painel = pygame.Rect(80, 50, LARGURA - 160, ALTURA - 100)
        self.painel(painel)
        self.escrever("O Caso do Grimório", self.fonte_grande, DOURADO, (LARGURA // 2, painel.y + 40))
        y = painel.y + 90
        for paragrafo in HISTORIA:
            y = self.escrever_paragrafo(paragrafo, self.fonte, COR_TEXTO, LARGURA // 2, y, painel.w - 80) + 16
        self.escrever("ENTER - Começar", self.fonte_negrito, BRANCO, (LARGURA // 2, painel.bottom - 30))

    def desenhar_jogo(self):
        cam = self.camera_x
        self.fase.desenhar(self.tela, cam)
        for inimigo in self.fase.inimigos:
            inimigo.desenhar(self.tela, cam)
        for projetil in self.projeteis:
            projetil.desenhar(self.tela, cam)
        self.jogador.desenhar(self.tela, cam)
        for e in self.efeitos:
            pygame.draw.circle(self.tela, e["cor"], (int(e["x"] - cam), int(e["y"])), max(1, e["vida"] // 8))
        self.desenhar_dica()
        self.desenhar_hud()

        if self.tempo_aviso > 0:
            ret = pygame.Rect(0, 0, 640, 44)
            ret.center = (LARGURA // 2, ALTURA - 40)
            self.painel(ret, borda=VERMELHO)
            self.escrever(self.aviso, self.fonte_pequena, COR_TEXTO, ret.center)
        if self.tempo_titulo_sala > 0:
            texto = self.fonte_grande.render(self.fase.nome, True, DOURADO)
            texto.set_alpha(min(255, self.tempo_titulo_sala * 4))
            self.tela.blit(texto, texto.get_rect(center=(LARGURA // 2, 110)))

    def desenhar_dica(self):
        jogador, pista, porta = self.jogador.rect, self.fase.pista, self.fase.porta
        dica = ""
        if not pista.coletada and jogador.colliderect(pista.rect.inflate(40, 40)):
            dica = "E - Examinar"
        elif jogador.colliderect(porta.rect):
            dica = "E - Entrar" if porta.aberta else "Porta selada"
        if dica:
            self.escrever(dica, self.fonte_negrito, BRANCO, (jogador.centerx - self.camera_x, jogador.y - 30))

    def desenhar_hud(self):
        barra = pygame.Surface((LARGURA, 40), pygame.SRCALPHA)
        barra.fill((10, 8, 20, 175))
        self.tela.blit(barra, (0, 0))
        for i in range(VIDAS_INICIAIS):
            self.desenhar_coracao(24 + i * 30, 20, i < self.jogador.vidas)
        encontradas = len(self.misterio.encontradas)
        self.escrever(f"Pistas: {encontradas}/{TOTAL_FASES}", self.fonte_negrito, DOURADO, (120, 9), centro=False)
        self.escrever(f"Sala {self.indice_fase + 1}/{TOTAL_FASES}: {self.fase.nome}",
                      self.fonte_negrito, COR_TEXTO, (LARGURA // 2, 20))
        minutos, segundos = divmod(int(self.tempo_restante), 60)
        cor = VERMELHO if self.tempo_restante < 60 else COR_TEXTO
        self.escrever(f"Amanhecer em {minutos}:{segundos:02d}", self.fonte_negrito, cor, (LARGURA - 110, 20))

    def desenhar_pista(self):
        self.desenhar_jogo()
        self.escurecer()
        painel = pygame.Rect(0, 0, 640, 280)
        painel.center = (LARGURA // 2, ALTURA // 2)
        self.painel(painel)
        self.escrever("Pista encontrada!", self.fonte_grande, DOURADO, (painel.centerx, painel.y + 40))
        y = self.escrever_paragrafo(self.texto_pista, self.fonte, COR_TEXTO, painel.centerx,
                                    painel.y + 95, painel.w - 70)
        self.escrever("(anotado no caderno de investigação)", self.fonte_pequena, (180, 175, 160),
                      (painel.centerx, y + 12))
        self.escrever("ENTER - Continuar", self.fonte_negrito, BRANCO, (painel.centerx, painel.bottom - 28))

    def desenhar_pausa(self):
        self.desenhar_jogo()
        self.escurecer()
        self.escrever("PAUSADO", self.fonte_titulo, DOURADO, (LARGURA // 2, ALTURA // 2 - 50))
        self.escrever("ESC - Continuar", self.fonte, COR_TEXTO, (LARGURA // 2, ALTURA // 2 + 20))
        self.escrever("M - Voltar ao menu", self.fonte, COR_TEXTO, (LARGURA // 2, ALTURA // 2 + 55))

    def desenhar_acusacao(self):
        self.desenhar_fundo_magico()
        self.escrever("Salão do Conselho", self.fonte_grande, DOURADO, (LARGURA // 2, 34))
        self.escrever("Quem roubou o grimório?", self.fonte, COR_TEXTO, (LARGURA // 2, 70))

        caderno = pygame.Rect(130, 88, LARGURA - 260, 100)
        self.painel(caderno)
        self.escrever("Caderno de investigação", self.fonte_negrito, DOURADO, (caderno.centerx, caderno.y + 16))
        for i, atributo in enumerate(self.misterio.encontradas):
            self.escrever("- " + self.misterio.resumo_pista(atributo), self.fonte_pequena, COR_TEXTO,
                          (caderno.centerx, caderno.y + 40 + i * 20))

        quantidade = len(SUSPEITOS)
        largura, espaco = 180, 6
        inicio_x = (LARGURA - (quantidade * largura + (quantidade - 1) * espaco)) // 2
        for i, suspeito in enumerate(SUSPEITOS):
            cartao = pygame.Rect(inicio_x + i * (largura + espaco), 204, largura, 270)
            escolhido = i == self.selecionado
            if escolhido:
                cartao.y -= 8
            self.painel(cartao, borda=DOURADO if escolhido else (90, 85, 110), alpha=235)
            retrato = carregar_imagem(suspeito["imagem"], (72, 72))
            centro = (cartao.centerx, cartao.y + 48)
            if retrato:
                self.tela.blit(retrato, retrato.get_rect(center=centro))
            else:
                pygame.draw.circle(self.tela, suspeito["cor"], centro, 36)
                pygame.draw.circle(self.tela, COR_PELE, (centro[0], centro[1] + 4), 18)
                pygame.draw.circle(self.tela, PRETO, (centro[0] - 6, centro[1] + 2), 2)
                pygame.draw.circle(self.tela, PRETO, (centro[0] + 6, centro[1] + 2), 2)
            # nome e título podem ocupar duas linhas no cartão estreito
            texto_largura = cartao.w - 12
            y = self.escrever_paragrafo(suspeito["nome"], self.fonte_negrito,
                                        DOURADO if escolhido else COR_TEXTO,
                                        cartao.centerx, cartao.y + 104, texto_largura, espaco=1)
            y = self.escrever_paragrafo(suspeito["titulo"], self.fonte_mini, (180, 175, 160),
                                        cartao.centerx, y + 2, texto_largura, espaco=1)
            pygame.draw.line(self.tela, (90, 85, 110), (cartao.x + 20, y + 2), (cartao.right - 20, y + 2))
            y += 16
            for linha in ficha(suspeito, self.misterio.encontradas):
                y = self.escrever_paragrafo(linha, self.fonte_mini, COR_TEXTO, cartao.centerx, y,
                                            texto_largura, espaco=1) + 4

        self.escrever("Setas - Escolher suspeito     ENTER - Acusar", self.fonte_negrito, BRANCO,
                      (LARGURA // 2, ALTURA - 26))

    def desenhar_final(self):
        self.desenhar_fundo_magico()
        venceu = self.estado == "vitoria"
        painel = pygame.Rect(110, 90, LARGURA - 220, ALTURA - 180)
        self.painel(painel, borda=DOURADO if venceu else VERMELHO)
        titulo = "CASO ENCERRADO!" if venceu else "FIM DE JOGO"
        self.escrever(titulo, self.fonte_titulo, DOURADO if venceu else VERMELHO, (LARGURA // 2, painel.y + 55))
        y = self.escrever_paragrafo(self.motivo, self.fonte, COR_TEXTO, LARGURA // 2, painel.y + 120, painel.w - 80)
        if venceu:
            minutos, segundos = divmod(int(self.tempo_restante), 60)
            self.escrever(f"Tempo restante até o amanhecer: {minutos}:{segundos:02d}", self.fonte_negrito,
                          DOURADO, (LARGURA // 2, y + 20))
        self.escrever("ENTER - Voltar ao menu     ESC - Sair", self.fonte_negrito, BRANCO,
                      (LARGURA // 2, painel.bottom - 30))


if __name__ == "__main__":
    Jogo().executar()
