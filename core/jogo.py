"""Jogo: agrega todo o estado compartilhado e as threads. Dono: Gabriel.

Um Jogo = uma partida. Reiniciar = encerrar() e criar um Jogo novo.
Ordem de criação (importa): config, estoque/placar/auditoria, QuadroTarefas, Recursos
(que avisam o quadro ao liberar), Salao, balcões. O QuadroTarefas NÃO pode usar
jogo.recursos nem jogo.estoque no __init__.
"""
from __future__ import annotations

import queue
import random
import threading
import time

from core.auditoria import Auditoria
from core.balcoes import BalcaoSaida, PilhaSuja
from core.cozinheiro import Cozinheiro
from core.gerador import GeradorClientes
from core.garcom import GarcomAuto, ProcessadorComandos
from core.estoque import Estoque
from core.modelos import Comando, Config, EstadoCozinheiro, Modo, NOMES_RECURSOS
from core.placar import Placar
from core.quadro import QuadroTarefas
from core.recursos import Recurso
from core.salao import Salao
from core.supervisor import Supervisor


class Jogo:
    def __init__(self, config: Config | None = None, dubles: bool = False):
        self.config = config or Config()
        c = self.config
        seguro = c.modo == Modo.SEGURO
        self.rng = random.Random(c.semente)
        self.parar = threading.Event()          # set = encerrar tudo
        self.pausado = threading.Event()        # set = partida pausada
        self.barreira = threading.Barrier(c.n_cozinheiros) if c.usar_barreira else None
        self.comandos: queue.Queue = queue.Queue()
        self._lock_tempo = threading.Lock()
        self._t0: float | None = None
        self._pausa_ini: float | None = None
        self._pausado_total = 0.0
        self._lock_ids = threading.Lock()
        self._ultimo_pedido = 0
        self._threads: list[threading.Thread] = []

        if dubles:      # TEMPORÁRIO: apagar com core/dubles.py quando o M1 estiver pronto
            from core.dubles import AuditoriaFalsa, EstoqueFalso, PlacarFalso, RecursoFalso
            aud_cls, est_cls, plac_cls, rec_cls = AuditoriaFalsa, EstoqueFalso, PlacarFalso, RecursoFalso
        else:
            aud_cls, est_cls, plac_cls, rec_cls = Auditoria, Estoque, Placar, Recurso

        self.auditoria = aud_cls(c)
        self.estoque = est_cls(c, seguro, self.auditoria)
        self.placar = plac_cls(c, seguro, self.auditoria)
        self.quadro = QuadroTarefas(self)
        capacidades = {'fogoes': c.n_fogoes, 'bancadas': c.n_bancadas, 'pia': c.n_pias,
                       'mesas': c.n_mesas, 'pratos': c.n_pratos}
        self.recursos = {n: rec_cls(n, capacidades[n], seguro, self._avisar_quadro)
                         for n in NOMES_RECURSOS}
        self.fogoes = self.recursos['fogoes']
        self.bancadas = self.recursos['bancadas']
        self.pia = self.recursos['pia']
        self.pratos = self.recursos['pratos']
        self.salao = Salao(self)
        self.balcao = BalcaoSaida(self)
        self.sujos = PilhaSuja(self)

        self.estados_cozinheiros = [EstadoCozinheiro.OCIOSO] * c.n_cozinheiros
        self.tarefa_cozinheiros = [''] * c.n_cozinheiros     # texto curto para o HUD
        self.bandeja: list = []                               # só aplicar() em garcom.py altera

    def _avisar_quadro(self) -> None:
        try:
            self.quadro.avisar()
        except NotImplementedError:     # tolerância temporária até o Henrique entregar o quadro
            pass

    # ---------- relógio da partida (desconta o tempo pausado) ----------
    def agora(self) -> float:
        with self._lock_tempo:
            if self._t0 is None:
                return 0.0
            ref = self._pausa_ini if self._pausa_ini is not None else time.monotonic()
            return ref - self._t0 - self._pausado_total

    def tempo_restante(self) -> float:
        return max(0.0, self.config.duracao_partida - self.agora())

    def pausar(self) -> None:
        with self._lock_tempo:
            if self._t0 is not None and self._pausa_ini is None:
                self._pausa_ini = time.monotonic()
        self.pausado.set()

    def continuar(self) -> None:
        with self._lock_tempo:
            if self._pausa_ini is not None:
                self._pausado_total += time.monotonic() - self._pausa_ini
                self._pausa_ini = None
        self.pausado.clear()

    # ---------- utilidades ----------
    def proximo_id_pedido(self) -> int:
        with self._lock_ids:
            self._ultimo_pedido += 1
            return self._ultimo_pedido

    def enviar_comando(self, comando: Comando) -> None:
        self.comandos.put(comando)

    # ---------- ciclo de vida ----------
    def iniciar(self) -> None:
        if self._threads:
            return
        self._t0 = time.monotonic()
        self._threads = [Cozinheiro(self, i) for i in range(self.config.n_cozinheiros)]
        self._threads += [GeradorClientes(self), Supervisor(self), ProcessadorComandos(self)]
        if self.config.garcom_auto:
            self._threads.append(GarcomAuto(self))
        for t in self._threads:
            t.start()

    def encerrar(self) -> None:
        self.parar.set()
        if self.barreira is not None:
            self.barreira.abort()       # solta cozinheiros presos na barreira (BrokenBarrierError)
        for t in self._threads:
            t.join(timeout=2)
        self._threads = []

    def terminou(self) -> str | None:
        """None enquanto a partida corre; 'ERROS' ou 'TEMPO' quando acaba."""
        if self.placar.erros >= self.config.limite_erros:
            return 'ERROS'
        if self.tempo_restante() <= 0:
            return 'TEMPO'
        return None

    # ---------- o que a interface lê ----------
    def snapshot(self) -> dict:
        """Monta o dicionário descrito em core/snapshot.py a partir de cada parte."""
        p = self.placar.snapshot()
        rec = {nome: r.snapshot() for nome, r in self.recursos.items()}
        q = self.quadro.snapshot()
        modo = self.config.modo
        return {
            'tempo_restante': self.tempo_restante(), 'modo': modo.name,
            'pontos': p['pontos'], 'erros': p['erros'], 'limite_erros': self.config.limite_erros,
            'servidos': p['servidos'], 'atrasados': p['atrasados'], 'cancelados': p['cancelados'],
            'mesas': self.salao.snapshot(), 'pedidos': q['pedidos'],
            'tarefas_prontas': q['tarefas_prontas'],
            'cozinheiros': [{'id': i, 'estado': e.name, 'tarefa': self.tarefa_cozinheiros[i]}
                            for i, e in enumerate(list(self.estados_cozinheiros))],
            'recursos': rec, 'estoque': self.estoque.snapshot(),
            'balcao': {'prontos': self.balcao.snapshot(), 'sujos': self.sujos.snapshot()},
            'pratos_limpos': rec['pratos']['capacidade'] - rec['pratos']['em_uso'],
            'bandeja': [{'prato_id': b.id, 'sujo': b.sujo, 'mesa': b.mesa}
                        for b in list(self.bandeja)],
            'auditoria': self.auditoria.relatorio(self) if modo == Modo.INSEGURO else None,
            'pausado': self.pausado.is_set(), 'fim': self.terminou(),
        }
