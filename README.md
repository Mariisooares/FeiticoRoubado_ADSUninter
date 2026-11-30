# O Feitiço Roubado

Demo de jogo 2D em Python + Pygame (pygame-ce). Veja o design completo em `DESIGN.md`.

## Rodar pelo código
```
.venv\Scripts\python.exe main.py
```
Em outro PC, crie o ambiente antes:
```
python -m venv .venv
.venv\Scripts\python.exe -m pip install pygame-ce pyinstaller
```

## Gerar o .exe e o ZIP de entrega
Dê dois cliques em `build.bat` (ou rode-o no terminal). Ele cria:
- `dist\FeiticoRoubado.exe` com as pastas `imagens\` e `sons\` ao lado;
- `FeiticoRoubado.zip`, que é o arquivo a ser entregue.

## Estrutura
| Arquivo | Conteúdo |
|---|---|
| `main.py` | Laço principal, estados (menu, história, como jogar, jogo, acusação, fim), câmera, HUD e telas |
| `entidades.py` | Jogador, inimigos (incluindo o chefe), feitiços, pista/baú e porta |
| `obstaculos.py` | Plataformas móveis e frágeis, mola, itens, alavanca, grade, perigos e decoração |
| `fases.py` | Mapas das 3 salas (texto), montagem dos objetos e desenho do cenário em camadas |
| `misterio.py` | Suspeitos, tipos de pista e sorteio do mistério de cada partida |
| `recursos.py` | Caminhos relativos e carregamento de imagens e sons |
| `config.py` | Constantes: janela, física, regras e cores |
