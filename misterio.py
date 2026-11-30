import random
from itertools import combinations

SUSPEITOS = [
    {"nome": "Lorde Corvane Draemir", "titulo": "Alquimista da Casa Draemir",
     "cor": (70, 70, 95), "imagem": "suspeito1.png",
     "pistas": {"cera": "negra", "mao": "esquerda", "vestigio": "pó de ouro",
                "perfume": "enxofre", "pegada": "botas de couro", "familiar": "corvo"}},
    {"nome": "Lady Isolde Vasthorn", "titulo": "Herdeira da Casa Vasthorn",
     "cor": (60, 120, 85), "imagem": "suspeito2.png",
     "pistas": {"cera": "negra", "mao": "direita", "vestigio": "cinzas de sálvia",
                "perfume": "lavanda", "pegada": "sandálias", "familiar": "gato"}},
    {"nome": "Mestre Aldric Penhaven", "titulo": "Guardião da Biblioteca",
     "cor": (140, 55, 55), "imagem": "suspeito3.png",
     "pistas": {"cera": "vermelha", "mao": "esquerda", "vestigio": "cinzas de sálvia",
                "perfume": "lavanda", "pegada": "sandálias", "familiar": "corvo"}},
    {"nome": "Irmã Maelis Thornwood", "titulo": "Curandeira do Templo",
     "cor": (150, 120, 60), "imagem": "suspeito4.png",
     "pistas": {"cera": "vermelha", "mao": "direita", "vestigio": "pó de ouro",
                "perfume": "lavanda", "pegada": "botas de couro", "familiar": "gato"}},
    {"nome": "Sir Bram Kestrel", "titulo": "Capitão da Guarda Real",
     "cor": (60, 90, 150), "imagem": "suspeito5.png",
     "pistas": {"cera": "vermelha", "mao": "direita", "vestigio": "cinzas de sálvia",
                "perfume": "enxofre", "pegada": "botas de couro", "familiar": "corvo"}},
]

TIPOS_PISTA = {
    "cera": {
        "ficha": "Lacre: cera {v}",
        "resumo": "O lacre era de cera {v}",
        "textos": [
            "Você encontra, {lugar}, um pedaço de lacre de cera {v}. "
            "O ladrão selou o grimório de novo para esconder o roubo.",
            "Há gotas de cera {v} {lugar}. Alguém selou uma carta aqui com pressa.",
        ],
    },
    "mao": {
        "ficha": "Mão: {v}",
        "resumo": "O ladrão usa a mão {v}",
        "textos": [
            "Você encontra, {lugar}, uma fechadura arrombada. "
            "Pelos arranhões, quem a forçou usou a mão {v}.",
            "Um bilhete amassado {lugar}. A tinta borrada mostra que "
            "foi escrito com a mão {v}.",
        ],
    },
    "vestigio": {
        "ficha": "Vestígio: {v}",
        "resumo": "Deixou um rastro de {v}",
        "textos": [
            "Há um rastro de {v} {lugar}. O ladrão passou por aqui!",
            "Você encontra vestígios de {v} {lugar}. "
            "O ladrão deixou isso para trás na fuga.",
        ],
    },
    "perfume": {
        "ficha": "Perfume: {v}",
        "resumo": "Cheirava a {v}",
        "textos": [
            "Ainda se sente um cheiro de {v} {lugar}. O ladrão esteve aqui há pouco tempo.",
            "Um lenço esquecido {lugar} tem perfume de {v}.",
        ],
    },
    "pegada": {
        "ficha": "Calçado: {v}",
        "resumo": "O ladrão usava {v}",
        "textos": [
            "Na poeira {lugar}, há pegadas de {v} indo e voltando.",
            "Você encontra marcas de {v} {lugar}. Foram feitas na pressa da fuga.",
        ],
    },
    "familiar": {
        "ficha": "Familiar: {v}",
        "resumo": "O familiar do ladrão é um {v}",
        "textos": [
            "Você encontra {detalhe} {lugar}. O ladrão trouxe o seu familiar mágico!",
            "Há {detalhe} {lugar}. Todo mago da Academia tem um familiar, "
            "e este é do ladrão.",
        ],
    },
}

DETALHES_FAMILIAR = {
    "corvo": "penas negras de corvo",
    "gato": "pelos de gato",
}

PISTAS_POR_PARTIDA = 3


def suspeitos_compativeis(tipos, culpado):
    return [s for s in SUSPEITOS
            if all(s["pistas"][t] == culpado["pistas"][t] for t in tipos)]


def combinacoes_validas(culpado):
    return [grupo for grupo in combinations(TIPOS_PISTA, PISTAS_POR_PARTIDA)
            if len(suspeitos_compativeis(grupo, culpado)) == 1]


def ficha(suspeito, tipos):
    return [TIPOS_PISTA[t]["ficha"].format(v=suspeito["pistas"][t]) for t in tipos]


class Misterio:
    def __init__(self):
        self.culpado = random.choice(SUSPEITOS)
        tipos = list(random.choice(combinacoes_validas(self.culpado)))
        random.shuffle(tipos)                  
        self.tipos_por_sala = tipos
        self.textos_por_sala = [random.choice(TIPOS_PISTA[t]["textos"]) for t in tipos]
        self.encontradas = []                  # tipos de pista já descobertos

    def registrar(self, sala):
        tipo = self.tipos_por_sala[sala]
        if tipo not in self.encontradas:
            self.encontradas.append(tipo)

    def texto_pista(self, sala, lugar):
        tipo = self.tipos_por_sala[sala]
        valor = self.culpado["pistas"][tipo]
        return self.textos_por_sala[sala].format(
            v=valor, lugar=lugar, detalhe=DETALHES_FAMILIAR.get(valor, valor))

    def resumo_pista(self, tipo):
        return TIPOS_PISTA[tipo]["resumo"].format(v=self.culpado["pistas"][tipo])

    def acusar(self, suspeito):
        return suspeito is self.culpado
