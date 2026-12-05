"""Tipos compartilhados do núcleo (sem pygame).

Dono: Gabriel. Mudança aqui só por PR avisado no grupo, porque todos dependem deste arquivo.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

Modo = Enum('Modo', 'SEGURO INSEGURO')
TipoTarefa = Enum('TipoTarefa', 'CORTAR TOSTAR GRELHAR FRITAR MONTAR LAVAR REPOR')
StatusTarefa = Enum('StatusTarefa', 'BLOQUEADA PRONTA EM_EXECUCAO CONCLUIDA CANCELADA')
StatusPedido = Enum('StatusPedido', 'NA_FILA EM_PREPARO PRONTO SERVIDO CANCELADO')
EstadoMesa = Enum('EstadoMesa', 'LIVRE ESPERANDO COMENDO SUJA')
EstadoCozinheiro = Enum(
    'EstadoCozinheiro',
    'OCIOSO CORTANDO TOSTANDO GRELHANDO FRITANDO MONTANDO LAVANDO REPONDO')
TipoComando = Enum('TipoComando', 'PEGAR ENTREGAR PAUSAR REINICIAR SAIR_MENU')
Tela = Enum('Tela', 'MENU CONTROLES JOGANDO PAUSADO FALHA RESULTADO')

# Chaves do dicionário Jogo.recursos (e de snapshot['recursos']).
NOMES_RECURSOS = ('fogoes', 'bancadas', 'pia', 'mesas', 'pratos')

# Valores aceitos em Placar.registrar(..., tipo, ...).
TIPOS_PLACAR = ('servido', 'atrasado', 'cancelado')


@dataclass(frozen=True)
class Passo:
    tipo: TipoTarefa                    # CORTAR, TOSTAR, GRELHAR ou FRITAR
    duracao: float                      # segundos
    recurso: str                        # 'bancadas' ou 'fogoes' (chave de NOMES_RECURSOS)


@dataclass(frozen=True)
class Ingrediente:
    nome: str
    valor: int                          # pontos
    passos: tuple[Passo, ...]           # cadeia: cada passo depende do anterior


@dataclass
class Tarefa:
    id: int
    pedido_id: int | None               # None em LAVAR e REPOR
    tipo: TipoTarefa
    ingrediente: str | None
    duracao: float
    recurso: str | None                 # 'bancadas', 'fogoes', 'pia' ou None
    pendentes: int                      # dependências ainda não concluídas
    dependentes: list[int]              # ids liberados quando esta concluir
    status: StatusTarefa = StatusTarefa.BLOQUEADA   # só muda pelo QuadroTarefas
    retira_estoque: bool = False        # True na 1a tarefa de cada ingrediente (tira 1 do estoque)


@dataclass
class Pedido:
    id: int
    mesa: int                           # número da mesa (1 a n_mesas)
    itens: tuple[str, ...]              # ingredientes sorteados
    pontos: int
    prazo: float                        # segundos
    criado_em: float                    # Jogo.agora() (sem o tempo pausado)
    status: StatusPedido = StatusPedido.NA_FILA     # só muda por QuadroTarefas.transicionar
    # paciencia_ate = criado_em + 1.5 * prazo
    # atrasado = agora > criado_em + prazo (calculado, não guardado)


@dataclass
class Prato:
    id: int
    ciclo: int = 0                      # +1 a cada vez que fica sujo
    pedido_id: int | None = None
    mesa: int | None = None             # destino, preenchido na montagem
    sujo: bool = False


@dataclass
class Mesa:
    numero: int
    estado: EstadoMesa = EstadoMesa.LIVRE           # só muda por Salao.transicionar
    pedido_id: int | None = None
    termina_em: float | None = None                 # Jogo.agora() do fim da refeição
    prato: Prato | None = None


@dataclass
class Comando:
    tipo: TipoComando
    alvo: str | None = None             # 'balcao_saida', 'balcao_sujos' ou 'mesa:3'


@dataclass
class Config:
    modo: Modo = Modo.SEGURO
    duracao_partida: float = 240
    n_cozinheiros: int = 3
    n_fogoes: int = 2
    n_bancadas: int = 2
    n_pias: int = 1
    n_mesas: int = 5
    n_pratos: int = 6
    estoque_inicial: int = 10
    estoque_max: int = 20
    limite_erros: int = 5
    intervalo_clientes: tuple[float, float] = (6, 12)
    tempo_comer: tuple[float, float] = (8, 15)
    tempo_lavar: float = 3
    bandeja_max: int = 2
    repor_qtd: int = 6
    atraso_critico: float = 0.001       # sleep dentro da seção crítica
    escala_tempo: float = 1.0           # multiplica tarefas, refeição e lavagem
    garcom_auto: bool = False           # só na demo: thread que faz o papel do garçom
    usar_barreira: bool = False         # só na demo: cozinheiros arrancam juntos
    semente: int | None = None          # semente do random (--semente da demo)


def config_demo(modo: Modo) -> Config:
    """Perfil de demonstração (seção 7.5 do documento). Valores a calibrar."""
    return Config(modo=modo, n_cozinheiros=8, intervalo_clientes=(0.02, 0.06),
                  escala_tempo=0.1, atraso_critico=0.01, estoque_inicial=2,
                  limite_erros=10**9, garcom_auto=True, usar_barreira=True)
