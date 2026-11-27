"""Configurações gerais do jogo: tamanho da janela, física e cores."""

TITULO = "O Feitiço Roubado"
TILE = 48                 # tamanho de cada bloco do mapa, em pixels
LARGURA = 960             # 20 blocos
ALTURA = 528              # 11 blocos
FPS = 60

# Fonte com "cara" medieval; se não existir no PC, o pygame usa a padrão
FONTE = "georgia,palatinolinotype,bookantiqua,timesnewroman"

# Física do jogador (valores por quadro, a 60 FPS)
GRAVIDADE = 0.8
VEL_JOGADOR = 4.5
FORCA_PULO = -15
VEL_MAX_QUEDA = 14

# Regras
VIDAS_INICIAIS = 3
TEMPO_TOTAL = 6 * 60          # segundos até o amanhecer
RECARGA_FEITICO = 22          # quadros entre um feitiço e outro
VEL_FEITICO = 9
FRAMES_INVENCIVEL = 90        # tempo piscando depois de levar dano

# Cores
BRANCO = (255, 255, 255)
PRETO = (0, 0, 0)
DOURADO = (240, 200, 90)
VERMELHO = (220, 70, 60)
COR_TEXTO = (235, 230, 215)
COR_MANTO = (88, 60, 160)
COR_CHAPEU = (60, 40, 120)
COR_PELE = (240, 205, 170)
COR_FEITICO = (120, 220, 255)
COR_FOGO = (255, 120, 40)
