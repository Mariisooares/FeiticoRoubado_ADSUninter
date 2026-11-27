"""O mistério: suspeitos, sorteio do culpado e textos das pistas."""
import random

SUSPEITOS = [
    {"nome": "Lorde Corvane Draemir", "titulo": "Alquimista da Casa Draemir",
     "cera": "negra", "mao": "esquerda", "vestigio": "pó de ouro",
     "cor": (70, 70, 95), "imagem": "suspeito1.png"},
    {"nome": "Lady Isolde Vasthorn", "titulo": "Herdeira da Casa Vasthorn",
     "cera": "negra", "mao": "direita", "vestigio": "cinzas de sálvia",
     "cor": (60, 120, 85), "imagem": "suspeito2.png"},
    {"nome": "Mestre Aldric Penhaven", "titulo": "Guardião da Biblioteca",
     "cera": "vermelha", "mao": "esquerda", "vestigio": "cinzas de sálvia",
     "cor": (140, 55, 55), "imagem": "suspeito3.png"},
]


def ficha(suspeito):
    """Linhas exibidas no cartão do suspeito na tela de acusação."""
    return [
        f"Lacre: cera {suspeito['cera']}",
        f"Escreve com a mão {suspeito['mao']}",
        f"Vestígio: {suspeito['vestigio']}",
    ]


class Misterio:
    def __init__(self):
        self.culpado = random.choice(SUSPEITOS)
        self.encontradas = []          # atributos já descobertos

    def registrar(self, atributo):
        if atributo not in self.encontradas:
            self.encontradas.append(atributo)

    def texto_pista(self, atributo):
        valor = self.culpado[atributo]
        if atributo == "cera":
            return (f"Um pedaço do lacre do grimório, feito de cera {valor}. "
                    "O ladrão selou o livro de novo para esconder o roubo.")
        if atributo == "mao":
            return (f"Arranhões na fechadura da cela das relíquias: "
                    f"quem a forçou usou a mão {valor}.")
        return (f"No parapeito da torre há um rastro de {valor}. "
                "O ladrão fugiu por aqui!")

    def resumo_pista(self, atributo):
        valor = self.culpado[atributo]
        return {"cera": f"O lacre era de cera {valor}",
                "mao": f"O ladrão usa a mão {valor}",
                "vestigio": f"Deixou um rastro de {valor}"}[atributo]

    def acusar(self, suspeito):
        return suspeito is self.culpado
