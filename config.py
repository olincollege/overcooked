"""Constantes do jogo: catálogo, modelos de pedido e layout provisório. Dono: Gabriel."""
from core.modelos import Ingrediente, Passo, TipoTarefa as T

JANELA = (960, 720)
FPS = 40
DIR_ASSETS = 'assets'

# Durações que o documento não listava (acrescentar na seção 4.3 do documento).
DURACAO_MONTAGEM = 2.0      # segundos, tarefa MONTAR
DURACAO_REPOR = 3.0         # segundos, tarefa REPOR
VALOR_MONTAGEM = 5          # pontos extras por pedido montado
PRAZO_BASE = 30.0           # prazo = PRAZO_BASE + FATOR_PRAZO * soma das durações
FATOR_PRAZO = 2.0
FATOR_PACIENCIA = 1.5       # paciencia = FATOR_PACIENCIA * prazo
LIMITE_REPOSICAO = 4        # REPOR quando o ingrediente tem menos que isto

CATALOGO = {
    'Pao': Ingrediente('Pao', 5, (Passo(T.CORTAR, 2, 'bancadas'),
                                  Passo(T.TOSTAR, 2, 'fogoes'))),
    'Carne': Ingrediente('Carne', 10, (Passo(T.GRELHAR, 4, 'fogoes'),)),
    'Queijo': Ingrediente('Queijo', 4, (Passo(T.CORTAR, 1, 'bancadas'),)),
    'Alface': Ingrediente('Alface', 3, (Passo(T.CORTAR, 2, 'bancadas'),)),
    'Tomate': Ingrediente('Tomate', 3, (Passo(T.CORTAR, 2, 'bancadas'),)),
    'Batata': Ingrediente('Batata', 8, (Passo(T.CORTAR, 3, 'bancadas'),
                                        Passo(T.FRITAR, 4, 'fogoes'))),
}

# Cada pedido: obrigatórios + de extras_min a extras_max extras sorteados entre 'extras'.
MODELOS_PEDIDO = (
    {'nome': 'Sanduiche', 'chance': 0.50, 'obrigatorios': ('Pao', 'Carne'),
     'extras': ('Queijo', 'Alface', 'Tomate'), 'extras_min': 0, 'extras_max': 3},
    {'nome': 'Salada', 'chance': 0.20, 'obrigatorios': ('Alface', 'Tomate'),
     'extras': ('Queijo',), 'extras_min': 0, 'extras_max': 1},
    {'nome': 'Porcao de batata', 'chance': 0.15, 'obrigatorios': ('Batata',),
     'extras': (), 'extras_min': 0, 'extras_max': 0},
    {'nome': 'Combo', 'chance': 0.15, 'obrigatorios': ('Pao', 'Carne', 'Batata'),
     'extras': ('Queijo', 'Alface', 'Tomate'), 'extras_min': 0, 'extras_max': 3},
)

# Layout PROVISÓRIO (x, y, largura, altura) para a janela 960x720.
ESTACOES = {
    'fogoes': (40, 30, 220, 120),
    'bancadas': (300, 30, 200, 100),
    'pia': (540, 30, 110, 90),
    'pilha_pratos': (690, 30, 90, 70),
    'despensa': (820, 30, 110, 90),
    'balcao_saida': (80, 290, 360, 60),
    'balcao_sujos': (520, 290, 360, 60),
    'mesa:1': (60, 480, 120, 100),
    'mesa:2': (240, 480, 120, 100),
    'mesa:3': (420, 480, 120, 100),
    'mesa:4': (600, 480, 120, 100),
    'mesa:5': (780, 480, 120, 100),
}
AREA_GARCOM = (0, 270, 960, 450)     # onde o garçom pode andar
MARGEM_INTERACAO = 30                # pixels ao redor da estação que contam como 'perto'
