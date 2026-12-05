# Sprint 0: o que tem no esqueleto

```
main.py                 abre a janela e mostra o snapshot de exemplo
config.py               catálogo, modelos de pedido, constantes e layout PROVISÓRIO
core/                   núcleo, sem pygame
  modelos.py            enums, dataclasses e Config (contrato de tipos)
  jogo.py               Jogo: agrega estado e threads, relógio com pausa, snapshot
  snapshot.py           formato do snapshot + snapshot_exemplo()
  dubles.py             versões simples e seguras (TEMPORÁRIO, até o marco M1)
  recursos.py estoque.py placar.py auditoria.py     (Gustavo)  contratos nos docstrings
  quadro.py cozinheiro.py                           (Henrique)
  salao.py balcoes.py gerador.py supervisor.py garcom.py   (Gabriel)
ui/                     view.py (Renan), controller.py e telas.py (Denis)
assets/                 manifesto + placeholders + LEIA-ME.md
tools/gerar_placeholders.py
tests/test_contratos.py
```

## Como os stubs funcionam
- Os métodos ainda não implementados fazem `raise NotImplementedError`, e o docstring do arquivo
  descreve o contrato (assinaturas, quem chama, o que cada modo faz).
- As threads (Cozinheiro, GeradorClientes, Supervisor, ProcessadorComandos, GarcomAuto) já existem e
  só esperam o jogo encerrar. Quem implementa substitui o `run()`.
- `Jogo(Config())` já cria tudo, `iniciar()` sobe as threads e `encerrar()` as junta. O teste
  `test_jogo_inicia_e_encerra_sem_deixar_threads` garante que nenhuma sobra.
- `Jogo(Config(), dubles=True)` troca Recurso, Estoque, Placar e Auditoria por versões simples,
  para Henrique e Gabriel trabalharem antes do M1.

## Diferenças em relação ao documento (seções 6 e 7)
Ao desenhar os contratos apareceram detalhes que o esboço não tinha. Estão aplicados no código:

- Nomes dos recursos no plural: `fogoes`, `bancadas`, `pia`, `mesas`, `pratos`.
- `Estoque(config, seguro, auditoria)` e `Placar(config, seguro, auditoria)` recebem a auditoria.
  `tentar_retirar(nome, id_cozinheiro)`, `repor(nome, qtd, id_cozinheiro)` e
  `Placar.registrar(delta_pontos, tipo, origem)` levam quem chamou. O total reposto fica só na Auditoria.
- `Tarefa.retira_estoque` marca a 1a tarefa de cada ingrediente (é quando ele sai do estoque).
- `Prato.mesa` e `Prato.sujo`. `Config.semente`. `Jogo.rng`, `proximo_id_pedido()`,
  `tarefa_cozinheiros`, `pausar()`, `continuar()`, `terminou()`.
- `QuadroTarefas`: `pedido(id)`, `criar_lavagem(prato)`, `reservar_pratos()` sem argumentos,
  `escolher(id_cozinheiro)` (usa o jogo), `avisar()` e `cancelar_pedido(pedido)`, que devolve o
  status anterior (o Supervisor decide o que fazer com o prato).
- `Salao.sentar(id_pedido)` devolve o número da mesa; `Salao.mesa(n)`. `BalcaoSaida.remover(pedido_id)`.
- Durações que o documento não listava, agora em `config.py`: montar 2 s, repor 3 s. Prazo = 30 s + 2 x
  soma das durações (incluindo a montagem). Acrescentar na seção 4.3 do documento.
- Em `snapshot['mesas']` não vai a lista de itens: a interface cruza com `snapshot['pedidos']` pelo id.
