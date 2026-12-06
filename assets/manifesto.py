"""Lista dos assets que o jogo espera: caminho (dentro de assets/) -> (largura, altura, cor do placeholder).

Convenção (Gabriel e Renan): PNG com transparência, nomes em minúsculas sem acento. O tamanho das
estações vem do layout em config.ESTACOES. Se o Renan mudar um tamanho, muda aqui e avisa o Gabriel.
"""
import config

_E = config.ESTACOES

ASSETS = {
    'cenario/salao.png': (960, 720, (60, 60, 70)),
    'telas/menu.png': (960, 720, (40, 50, 80)),
    'telas/falha.png': (960, 720, (90, 40, 40)),
    'telas/resultado.png': (960, 720, (40, 80, 50)),
    'personagens/garcom_vazio.png': (48, 64, (70, 130, 200)),
    'personagens/garcom_pronto.png': (48, 64, (70, 170, 200)),
    'personagens/garcom_sujo.png': (48, 64, (120, 100, 200)),
    'personagens/cozinheiro_1.png': (48, 64, (230, 230, 230)),
    'personagens/cozinheiro_2.png': (48, 64, (220, 220, 200)),
    'personagens/cozinheiro_3.png': (48, 64, (240, 220, 220)),
    'personagens/cliente_esperando.png': (48, 64, (200, 170, 90)),
    'personagens/cliente_comendo.png': (48, 64, (90, 200, 120)),
    'icones/pao.png': (32, 32, (222, 184, 135)),
    'icones/carne.png': (32, 32, (150, 70, 60)),
    'icones/queijo.png': (32, 32, (250, 210, 60)),
    'icones/alface.png': (32, 32, (110, 190, 90)),
    'icones/tomate.png': (32, 32, (220, 60, 50)),
    'icones/batata.png': (32, 32, (240, 200, 110)),
    'icones/prato_limpo.png': (32, 32, (245, 245, 245)),
    'icones/prato_pronto.png': (32, 32, (250, 200, 120)),
    'icones/prato_sujo.png': (32, 32, (150, 130, 110)),
    'icones/estado_ocioso.png': (24, 24, (150, 150, 150)),
    'icones/estado_cortando.png': (24, 24, (200, 120, 60)),
    'icones/estado_tostando.png': (24, 24, (190, 140, 70)),
    'icones/estado_grelhando.png': (24, 24, (200, 70, 50)),
    'icones/estado_fritando.png': (24, 24, (230, 190, 60)),
    'icones/estado_montando.png': (24, 24, (90, 160, 200)),
    'icones/estado_lavando.png': (24, 24, (80, 170, 220)),
    'icones/estado_repondo.png': (24, 24, (120, 190, 120)),
    'estacoes/fogoes.png': (*_E['fogoes'][2:], (120, 120, 130)),
    'estacoes/bancadas.png': (*_E['bancadas'][2:], (170, 140, 100)),
    'estacoes/pia.png': (*_E['pia'][2:], (160, 190, 210)),
    'estacoes/pilha_pratos.png': (*_E['pilha_pratos'][2:], (230, 230, 230)),
    'estacoes/despensa.png': (*_E['despensa'][2:], (150, 110, 70)),
    'estacoes/balcao_saida.png': (*_E['balcao_saida'][2:], (190, 160, 120)),
    'estacoes/balcao_sujos.png': (*_E['balcao_sujos'][2:], (140, 120, 100)),
    'estacoes/mesa.png': (*_E['mesa:1'][2:], (160, 110, 70)),
}
