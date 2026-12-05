"""Quadro de tarefas: o monitor (Condition) da cozinha. Dono: Henrique.

CONTRATO
- QuadroTarefas(jogo)
    NÃO acessar jogo.recursos, jogo.estoque etc. no __init__: o Jogo cria o quadro ANTES deles.
- montar_grafo(pedido, proximo_id) -> list[Tarefa]      (função pura, testável sem threads)
    Uma cadeia por ingrediente (config.CATALOGO[nome].passos); a 1a tarefa de cada cadeia tem
    retira_estoque=True. Tarefa MONTAR (DURACAO_MONTAGEM, recurso None) depende da última tarefa
    de cada cadeia. Todas nascem BLOQUEADA; 'pendentes' e 'dependentes' preenchidos.
    As durações são as de config (segundos base): quem executa multiplica por config.escala_tempo.
- novo_pedido(pedido)        Registra o pedido (NA_FILA) e seu grafo. Não libera tarefas ainda.
- reservar_pratos()          Em ordem de chegada: jogo.recursos['pratos'].tentar(); se deu,
                             NA_FILA -> EM_PREPARO e as tarefas raiz viram PRONTA. Para no 1o que falhar.
- criar_lavagem(prato)       Cria uma tarefa LAVAR já PRONTA (recurso 'pia'). Chamada por PilhaSuja.empilhar.
- escolher(id_cozinheiro) -> Tarefa | None
    Segue a lista de prioridades da seção 4.6 do documento. Para cada candidata, tenta o recurso
    (jogo.recursos[t.recurso].tentar()) e, se t.retira_estoque, o ingrediente
    (jogo.estoque.tentar_retirar). Nunca bloqueia. Devolve a tarefa já EM_EXECUCAO e com o recurso
    RESERVADO: quem executa deve chamar liberar() ao terminar. Chama reservar_pratos() antes de escolher.
    SEGURO: marca EM_EXECUCAO dentro do lock (via transicionar).
    INSEGURO: lê PRONTA, sleep(config.atraso_critico), marca EM_EXECUCAO sem conferir.
- concluir(tarefa)           CONCLUIDA; decrementa 'pendentes' das dependentes (as que chegam a 0 viram
                             PRONTA); notify_all.
- transicionar(obj, de, para) -> bool    Para Pedido ou Tarefa. Só vale se o status ainda for 'de'.
                             True só para quem ganhou. ÚNICA forma de mudar status.
- cancelar_pedido(pedido) -> StatusPedido | None
    Tenta ir de NA_FILA/EM_PREPARO/PRONTO para CANCELADO e cancela as tarefas. Devolve o status
    ANTERIOR se ganhou, None se perdeu a corrida. Quem chama (Supervisor) decide o prato:
    NA_FILA: nada; EM_PREPARO: jogo.recursos['pratos'].liberar(); PRONTO: tira do balcão
    (balcao.remover) e manda para PilhaSuja. Cozinheiro que perde EM_PREPARO -> PRONTO descarta o
    prato SEM liberar nada (o Supervisor já liberou).
- avisar()                   notify_all. É o 'ao_liberar' dos Recursos.
- esperar(timeout)           wait com timeout; acordado por tarefa pronta ou recurso liberado.
- pedido(id) -> Pedido | None
- snapshot() -> dict
    {'pedidos': [{'id','mesa','itens','status','prazo_restante','paciencia_restante','atrasado'}],
     'tarefas_prontas': int}
"""
from __future__ import annotations

from typing import Callable

from core.modelos import Pedido, Tarefa


def montar_grafo(pedido: Pedido, proximo_id: Callable[[], int]) -> list[Tarefa]:
    raise NotImplementedError


class QuadroTarefas:
    def __init__(self, jogo):
        self.jogo = jogo

    def novo_pedido(self, pedido: Pedido) -> None:
        raise NotImplementedError

    def reservar_pratos(self) -> None:
        raise NotImplementedError

    def criar_lavagem(self, prato) -> None:
        raise NotImplementedError

    def escolher(self, id_cozinheiro: int) -> Tarefa | None:
        raise NotImplementedError

    def concluir(self, tarefa: Tarefa) -> None:
        raise NotImplementedError

    def transicionar(self, obj, de, para) -> bool:
        raise NotImplementedError

    def cancelar_pedido(self, pedido: Pedido):
        raise NotImplementedError

    def avisar(self) -> None:
        raise NotImplementedError

    def esperar(self, timeout: float) -> None:
        raise NotImplementedError

    def pedido(self, id_pedido: int) -> Pedido | None:
        raise NotImplementedError

    def snapshot(self) -> dict:
        raise NotImplementedError
