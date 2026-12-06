# O Feitiço Roubado

Repositório: https://github.com/Mariisooares/FeiticoRoubado_ADSUninter

Jogo 2D de plataforma com investigação, feito em Python com Pygame. 

Na véspera da coroação do jovem rei Theodric, o **Grimório das Sete Chamas** foi roubado da Academia Arcana de Valdris. 
Sem ele, o feitiço que protege o reino se desfaz ao amanhecer. 
O jogador é um aprendiz de mago e investigador da Ordem: atravessa três salas cheias de armadilhas e
inimigos, encontra uma pista em cada uma e, no fim, acusa o traidor diante do Conselho. 

O culpado e as pistas são sorteados a cada partida.

Trabalho da disciplina **Linguagem de Programação Aplicada** (Uninter, ADS, 2026).

![Tela inicial do jogo](docs/menu.png)

## Funcionalidades

- Três salas maiores que a tela, com câmera que acompanha o mago e fundo em camadas (efeito parallax).
- Plataforma: pulo de altura variável, feitiços, plataformas móveis, piso que desmorona, mola, lava, espinhos,
  jatos de fogo e estalactites que caem.
- Seis tipos de inimigo, incluindo um chefe com barra de vida e música própria.
- Corações e vidas: um golpe tira 1 coração; sem corações, perde-se uma vida e volta-se para a última vela acesa.
- Itens: cristais de mana (30 cristais = 1 vida extra), velas que servem de ponto de retorno e uma chave que abre o baú
  da pista.
- Mistério sorteado a cada partida: culpado entre 5 suspeitos e 3 pistas que, juntas, apontam só para ele.
- Tela de acusação com as fichas dos suspeitos mostrando apenas o que foi descoberto.
- Limite de tempo: 10 minutos até o amanhecer.
- Imagens e sons opcionais: se um arquivo faltar, o jogo desenha o elemento com formas geométricas ou fica sem aquele som.
- Geração de um executável (.exe) e de um ZIP para entrega com um clique.
- Ícone da janela com o mago do jogo.

## Tecnologias

| Tecnologia | Uso |
| --- | --- |
| Python 3 | Linguagem |
| pygame-ce 2.5 | Janela, desenho, teclado, imagens, sons e música |
| random / itertools | Sorteio do mistério e combinações de pistas |
| math | Movimentos com seno e cosseno, distâncias e ângulos |
| PyInstaller | Geração do executável para Windows |

## Pré-requisitos

- Python 3.12 ou superior (desenvolvido com 3.15)
- Git
- Windows para gerar o .exe com o `build.bat` (o jogo em si também roda no Linux e no macOS pelo código)

## Instalação

```powershell
git clone https://github.com/Mariisooares/FeiticoRoubado_ADSUninter.git
cd FeiticoRoubado_ADSUninter
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

No Linux ou macOS, ative o ambiente com `source .venv/bin/activate`.

Se o PowerShell recusar a ativação, rode uma vez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

## Como executar

```powershell
python main.py
```

Sem ativar o ambiente, também funciona com `.venv\Scripts\python.exe main.py`.

## Como jogar

### Controles

| Tecla | Ação |
| --- | --- |
| Setas ou A / D | Mover |
| Espaço, W ou seta para cima | Pular (segurar = pulo mais alto) |
| Z | Lançar feitiço |
| E | Examinar a pista, abrir o baú, puxar a alavanca, abrir a porta |
| ESC | Pausar (na pausa, M volta ao menu) |
| Enter | Avançar telas e confirmar a acusação |

### Fluxo do jogo

**Menu** → **História** → **Como jogar** → **Biblioteca** → **Masmorra** → **Torre** → **Salão do Conselho**
(acusação) → **Vitória** ou **Derrota**.

Em cada sala há **1 pista** e uma **porta selada**. A porta só abre depois que a pista é examinada (na Torre, também é
preciso derrotar o chefe).

### Corações, vidas e itens

| Situação | O que acontece |
| --- | --- |
| Golpe (inimigo, feitiço inimigo, espinho, fogo, estalactite) | Tira 1 coração; o mago é empurrado para trás, continua onde está e pisca por 1,5 s sem levar dano |
| Acabaram os 3 corações | Perde 1 vida, volta para a última vela acesa e os corações enchem de novo |
| Queda em abismo ou lava | Tira 1 coração e volta para a última vela acesa |
| Acabaram as vidas | Fim de jogo |
| Cristal de mana | A cada 30, ganha 1 vida (máximo 5). O HUD mostra o progresso, por exemplo "9/30" |
| Vela | Acende ao ser tocada e vira o ponto de retorno. São 2 por sala |
| Chave | Abre o baú trancado da Masmorra, onde está a pista |

### Salas

| Sala | Desafios | Objetivo extra |
| --- | --- | --- |
| Biblioteca Proibida | Livros voadores (plataformas móveis), piso que desmorona, runa de impulso (mola), espinhos, diabretes, morcegos | Puxar a alavanca ao lado do portão de ferro para abrir caminho até a porta |
| Masmorra das Relíquias | Lava, pedras sobre a lava, estalactites, jatos de fogo, elevador mágico, armadura viva, fantasma, gárgula | Achar a chave para abrir o baú da pista |
| Torre do Observatório | Escalada, piso que desmorona sobre o abismo, livro voador, mola até o topo, fantasma, armadura | Derrotar o Guardião de Pedra para liberar a porta |

![Masmorra das Relíquias: lava, jato de fogo, cristais e a vela acesa](docs/masmorra.png)

### Inimigos

| Inimigo | Comportamento | Feitiços para derrotar |
| --- | --- | --- |
| Diabrete | Anda de um lado para o outro e não cai das plataformas | 2 |
| Morcego | Voa em ondas | 1 |
| Gárgula | Fica parada e cospe fogo quando o jogador chega perto | 4 |
| Fantasma | Atravessa paredes e persegue o jogador devagar | 2 |
| Armadura viva | Patrulha; ao ver o jogador, treme, o olho acende e ela investe com a lança | 3 |
| Guardião de Pedra (chefe) | Acorda quando o jogador se aproxima, arremessa pedras e, com metade da vida, fica avermelhado, mais rápido e passa a saltar | 14 |

![Luta contra o Guardião de Pedra na Torre do Observatório](docs/chefe.png)

### Vitória e derrota

- **Vitória:** passar pelas 3 salas e acusar o suspeito certo. A tela final mostra quanto tempo faltava para o amanhecer.
- **Derrota:** perder todas as vidas, deixar o tempo acabar ou acusar o suspeito errado.

## O mistério

A cada partida o jogo sorteia:

1. o **culpado**, entre 5 suspeitos;
2. **quais 3 tipos de pista** aparecem (entre 6) e em qual sala fica cada uma;
3. o **texto** de cada pista (2 versões por tipo).

Cada característica é compartilhada por 2 ou 3 suspeitos, então nenhuma pista sozinha revela o culpado: é preciso
cruzar as três com as fichas. O sorteio só aceita grupos de 3 tipos que, juntos, combinam com **um único** suspeito.

| Suspeito | Lacre | Mão | Vestígio | Perfume | Calçado | Familiar |
| --- | --- | --- | --- | --- | --- | --- |
| Lorde Corvane Draemir (alquimista) | negra | esquerda | pó de ouro | enxofre | botas de couro | corvo |
| Lady Isolde Vasthorn (herdeira) | negra | direita | cinzas de sálvia | lavanda | sandálias | gato |
| Mestre Aldric Penhaven (bibliotecário) | vermelha | esquerda | cinzas de sálvia | lavanda | sandálias | corvo |
| Irmã Maelis Thornwood (curandeira) | vermelha | direita | pó de ouro | lavanda | botas de couro | gato |
| Sir Bram Kestrel (capitão da guarda) | vermelha | direita | cinzas de sálvia | enxofre | botas de couro | corvo |

Na tela de acusação, as fichas mostram só as características dos tipos de pista encontrados na partida.

![Salão do Conselho: caderno de investigação e fichas dos suspeitos](docs/acusacao.png)

## Como o código funciona

### Laço principal e estados

O jogo roda num laço que se repete 60 vezes por segundo: lê o teclado, atualiza tudo e desenha a tela. A variável
`estado` diz em que tela o jogo está (`menu`, `historia`, `como_jogar`, `jogando`, `pista`, `pausa`, `acusacao`,
`vitoria`, `derrota`), e um dicionário liga cada estado à função que desenha aquela tela.

### Salas desenhadas como texto

Cada sala é uma lista de 16 textos (linhas). Cada caractere vira um bloco ou um objeto quando a sala é montada:

| Caractere | Significado | Caractere | Significado |
| --- | --- | --- | --- |
| `#` | Bloco | `P` | Início do jogador |
| `.` | Vazio | `C` | Pista |
| `^` | Espinhos | `D` | Porta |
| `~` | Lava | `k` | Chave |
| `H` / `V` | Plataforma móvel (horizontal / vertical) | `*` | Cristal |
| `X` | Piso que desmorona | `K` | Vela |
| `R` | Mola | `L` | Alavanca |
| `\|` | Grade | `t` | Tocha |
| `F` | Jato de fogo | `i` `m` `g` | Diabrete, morcego, gárgula |
| `v` | Estalactite | `f` `a` `O` | Fantasma, armadura, chefe |

Dois laços `for` percorrem linhas e colunas; a posição na tela é `coluna × 48` e `linha × 48` pixels.

### Física e colisão

- Todo quadro, a gravidade (0,8) é somada à velocidade vertical, até o limite de queda (14).
- `mover_e_colidir` move primeiro no eixo X e depois no Y; se a entidade entrar num bloco, ela é empurrada para fora.
  Assim o jogador para nas paredes e fica em pé no chão.
- Pulo variável: soltar o botão antes do topo corta a subida.
- Plataformas móveis seguem `(1 − cos(t)) / 2 × alcance`, indo e voltando com desaceleração nas pontas. Se o
  jogador está em cima, ele é carregado junto.

### Máquinas de estado

Vários objetos mudam de comportamento conforme um estado e um contador de quadros:

| Objeto | Estados |
| --- | --- |
| Piso que desmorona | firme → tremendo → caindo → sumido → firme |
| Estalactite | presa → tremendo → caindo → quebrada |
| Armadura viva | patrulha → preparando → investida → cansada |
| Jato de fogo | apagado → aviso (faíscas) → aceso, num ciclo de 180 quadros |

### Câmera e cenário

- A câmera segue o jogador na horizontal e, na vertical, anda 12% da distância por quadro, o que deixa o movimento suave.
- O fundo tem duas camadas que andam 25% e 50% da velocidade da câmera (parallax).
- Os blocos da sala são desenhados uma única vez numa imagem grande; a cada quadro o jogo só copia o pedaço visível.
- Brilhos de tochas, lava e itens usam mistura aditiva: a cor do brilho é somada à da tela, como uma luz.

### Comunicação entre a sala e o jogo

A sala não toca sons nem tira vidas: ela devolve uma lista de **eventos**, como `("cristal", posição)`, `("dano",
origem)` ou `("queda",)`, e o `main.py` decide o que fazer com cada um. Assim, a sala cuida das regras do cenário e o
jogo cuida de sons, vidas e telas.

### Sorteio do mistério

`combinacoes_validas` usa `itertools.combinations` para gerar todos os grupos de 3 tipos de pista e guarda só os grupos
em que um único suspeito combina com o culpado. Depois, `random.choice` escolhe um desses grupos e `random.shuffle`
distribui as pistas pelas salas.

### Imagens e sons opcionais

`carregar_imagem` procura o arquivo na pasta `imagens`; se não achar, devolve `None` e a classe desenha uma versão com
formas geométricas. O mesmo vale para os sons. Os caminhos são relativos à pasta do jogo, então funcionam tanto pelo
`main.py` quanto pelo .exe.

## Gerar o executável e o ZIP

Dê dois cliques no `build.bat` (ou rode-o no terminal). Ele:

1. gera `dist\FeiticoRoubado.exe` com o PyInstaller (`--onefile`, tudo num único .exe);
2. copia as pastas `imagens\` e `sons\` para o lado do .exe, mantendo a mesma hierarquia de pastas do projeto;
3. copia também o `LEIA-ME.txt`, este `README.md` e a pasta `docs\` (imagens do README);
4. cria o `FeiticoRoubado.zip` (exe + assets + documentação), que é o arquivo de entrega.

O mesmo resultado pode ser obtido à mão, no CMD aberto na pasta do projeto:

```bat
pyinstaller --onefile --windowed --name FeiticoRoubado main.py
xcopy /E /I imagens dist\imagens
xcopy /E /I sons dist\sons
```

- `--windowed` evita que uma janela preta do CMD abra junto com o jogo. Se o .exe der erro, o PyInstaller mostra a
  mensagem numa janela; para ver o erro no terminal, rode `python main.py` ou gere o .exe sem `--windowed` e execute-o
  pelo CMD.
- As imagens e os sons não entram no .exe. Como o código monta os caminhos a partir da pasta onde está o .exe (caminho
  relativo), basta que `imagens\` e `sons\` fiquem ao lado dele.
- O antivírus pode travar (ou até remover) o .exe recém-criado. Por isso o script tenta criar o ZIP até 20 vezes. Se o
  .exe sumir da pasta `dist`, libere-o no antivírus e gere de novo.

## Estrutura do projeto

```text
main.py            laço principal, estados, câmera, HUD e todas as telas
config.py          constantes: janela, física, regras e cores
entidades.py       jogador, feitiços, inimigos (incluindo o chefe), pista/baú e porta
obstaculos.py      plataformas, mola, itens, alavanca, grade, perigos e decoração
fases.py           mapas das 3 salas, montagem dos objetos e desenho do cenário em camadas
misterio.py        suspeitos, tipos de pista e sorteio do mistério
recursos.py        caminhos relativos e carregamento de imagens, sons e músicas
imagens/           imagens opcionais (LEIA-ME.txt lista nomes e tamanhos)
sons/              efeitos e músicas (LEIA-ME.txt lista os arquivos)
docs/              capturas de tela usadas neste README
build.bat          gera o .exe e o ZIP de entrega
requirements.txt   dependências
LEIA-ME.txt        instruções rápidas que vão dentro do ZIP de entrega
DESIGN.md          documento de design do jogo
```

## Decisões tomadas a partir dos testes

O jogo foi jogado e ajustado várias vezes. Algumas mudanças vieram diretamente desses testes:

- **Regra de dano única e clara:** separar corações (saúde) de vidas resolveu a confusão entre "levar um golpe" e
  "cair num buraco". As regras são explicadas uma vez, na tela "Como jogar".
- **Menos texto, mais retorno visual:** acender uma vela não mostra mensagem, e a alavanca fica ao lado do portão para
  que o jogador veja o portão subindo.
- **Avisos no alto da tela**, curtos e com fade, para não cobrir o chão.
- **Pergaminhos de história, depoimentos e testemunha foram removidos:** pareciam obrigatórios ou não ajudavam na
  dedução. As 3 pistas já formam um mistério claro.
- **Imagens escolhidas no jogo:** cada imagem foi comparada com o desenho do código; ficaram só as que melhoraram o
  visual. No chefe e na armadura, o código muda a cor da imagem para mostrar o estado (dormindo, furioso, atingido).

## Testes

Durante o desenvolvimento, o jogo foi testado sem abrir janela (modo `dummy` do SDL) com um "jogador robô" que segura
teclas, para garantir que todos os trechos podem ser alcançados: mola até a alavanca, livro voador, piso que desmorona,
pedras sobre a lava, elevador até a chave, mola até o topo da torre e derrota do chefe. Também foram verificadas as
regras de dano (golpe, queda e perda de vida) e o portão visível ao puxar a alavanca.

O sorteio do mistério foi executado 20.000 vezes, e em todas as partidas as 3 pistas apontaram para um único suspeito.

## Créditos

| Recurso | Uso no jogo | Autor | Licença |
| --- | --- | --- | --- |
| [Tiny Dungeon](https://kenney.nl/assets/tiny-dungeon) | Mago, diabrete, morcego, gárgula, armadura viva, chefe (recolorido em tons de pedra) e retratos dos suspeitos | Kenney | CC0 |
| [Dungeon Asset Pack](https://pixel-poem.itch.io/dungeon-assetpuck) | Chave | Pixel_Poem | Uso livre em projetos; o pacote não pode ser redistribuído |
| Music Jingles | Som de derrota | Kenney | CC0 |
| [Dark Horse](https://opengameart.org/content/dark-horse) | Música de fundo | Centurion_of_war | CC0 |
| [Hey Boss!](https://opengameart.org/content/hey-boss) | Música da luta contra o chefe | megupets ([megupets.com](http://www.megupets.com)) | CC0 |
| [8-Bit Victory Loop](https://opengameart.org/content/8-bit-victory-loop) | Música da vitória | Wolfgang_ | CC0 |
| Efeitos sonoros | Pulo, feitiço, dano, cristal, pista e outros | Gerados no [sfxr](https://sfxr.me) | Criação própria |

O cenário, os blocos, os cristais, as velas, o baú, a porta, a alavanca, a grade, a mola, as plataformas, as
estalactites, o fogo, a lava, o fantasma e a lança da armadura são desenhados pelo próprio código.

## Autora

- Mariana Soares
