# Primeiras tarefas de cada um

Antes de tudo: clonar, criar o ambiente e rodar `python -m pytest` (ver CONTRIBUINDO.md).
Cada contrato está no docstring do início do arquivo. Seções citadas são do documento do projeto.

## Henrique: quadro de tarefas e cozinheiros (core/quadro.py, core/cozinheiro.py)
Ler: docstrings dos dois arquivos; seções 4.6 e 7.2.
- [ ] Já pode, sem esperar ninguém: `montar_grafo(pedido, proximo_id)` e a função de prioridade, com
      `tests/test_quadro.py` (sem threads), usando só `core/modelos.py` e `config.py`.
- [ ] `QuadroTarefas` completo (transicionar, escolher, concluir, cancelar_pedido, esperar/avisar),
      testando com `Jogo(Config(), dubles=True)`.
- [ ] `Cozinheiro.run()` conforme o docstring. Use mock de `BalcaoSaida` e `PilhaSuja` até o Denis entregar.
- [ ] Marco M3: 3 cozinheiros processam pedidos fixos em paralelo, respeitando fogões e bancadas, e
      nenhum fica ocioso havendo trabalho pronto.

## Gustavo: sincronização e demonstração (core/recursos.py, estoque.py, placar.py, auditoria.py, demo_corrida.py)
Ler: docstrings dos quatro arquivos; seções 7.1, 7.4 e 7.5.
- [ ] Marco M1 (o mais urgente, libera Henrique e Denis): `Recurso`, `Estoque` e `Placar` na versão
      SEGURA, mais a `Auditoria` básica. Testes em `tests/test_concorrencia_seguro.py`: muitas threads,
      limite nunca excedido, estoque nunca negativo, pontos iguais à soma dos deltas.
- [ ] Avisar o Gabriel para remover `core/dubles.py` e o parâmetro `dubles`.
- [ ] Versão INSEGURA com o sleep dentro da janela da corrida, e `Auditoria.relatorio`.
- [ ] `demo_corrida.py` com `--modo`, `--cozinheiros`, `--duracao`, `--semente`, usando `config_demo`.
      Depende do GarcomAuto do Gabriel (M4).

## Denis: salão e pratos (core/salao.py, balcoes.py, gerador.py, supervisor.py, garcom.py)
Ler: docstrings dos cinco arquivos; seções 4.4, 4.5 e 7.2.
- [ ] Já pode: `sortear_pedido` e `calcular_pontos` (funções puras) com `tests/test_gerador.py`.
- [ ] `Salao` (sentar, transicionar, snapshot), `BalcaoSaida` e `PilhaSuja`, com `dubles=True`.
- [ ] `Supervisor`, `GeradorClientes`, `aplicar`, `ProcessadorComandos` e `GarcomAuto`.
- [ ] Marco M4: clientes chegam, sentam, comem, saem; o prato volta pela pia à pilha de limpos.

## Renan: arte e visual (assets/, CREDITS.md, ui/view.py)
Ler: assets/LEIA-ME.md, `ESTACOES` em config.py, core/snapshot.py; seções 8 e 9.
- [ ] Escolher os pacotes de arte (OpenGameArt.org, itch.io, Kenney.nl). Conferir a licença (CC0 ou
      CC-BY) e registrar em CREDITS.md.
- [ ] Marco M2: desenhar o cenário 960x720 e passar ao Gabriel as coordenadas finais das estações
      (atualizam `ESTACOES` em config.py).
- [ ] Trocar os placeholders pelos arquivos finais, com o MESMO nome.
- [ ] `ui/view.py`: salão, HUD e telas (menu, controles, pausa, falha, resultado), usando
      `snapshot_exemplo()`. `python main.py` mostra o resultado.

## Gabriel: integração
- [ ] Sprint 0: subir este esqueleto, preencher o CODEOWNERS, proteger a main.
- [ ] M2: trocar os Rects provisórios pelas coordenadas do Renan.
- [ ] M5: `ui/telas.py`, `ui/controller.py` (F e E do protótipo), `main.py` com a máquina de telas.
