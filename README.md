# evolve — tracker de evolução nos estudos

Projeto pessoal pra acompanhar minha jornada no roadmap full-stack.
Escrito em Python puro (stdlib), com POO — porque é a fase atual do roadmap.

## Uso

```bash
python main.py status            # resumo: progresso, horas, foco atual
python main.py roadmap           # fases e módulos com lições (4/6)
python main.py tick 8            # conclui +1 lição do módulo 8
python main.py progress 8 4      # define exatamente 4 lições feitas
python main.py done 8            # conclui o módulo inteiro
python main.py log 90 -t 8 -n "estudei SOLID"   # registra sessão
python main.py note "aprendi X"  # diário de aprendizado
python main.py journal           # últimas anotações
```

## Estrutura

```
tracker/
  models.py    # Topic, Roadmap, StudySession, JournalEntry, Status
  storage.py   # Storage (ABC) -> JsonStorage  (troca por SQLite depois)
  cli.py       # comandos do terminal
data/
  roadmap.json   # edite aqui pra bater com o roadmap que você segue
  progress.json  # sessões e diário (criado automaticamente)
main.py
```

## Dashboard web

```bash
python web/server.py   # http://localhost:8001
```

Página inicial com todas as fases do roadmap. Clicando num módulo
abre a página dele: sessões, datas das lições e anotações (dá pra
concluir lição e salvar anotação por lá também).

A aba **Laboratório de Código** abre o ambiente de exercícios
direto no dashboard (também acessível em `/lab`).

## Exercícios (Laboratório de Código)

O laboratório roda dentro do dashboard (`web/server.py`) — não
precisa de servidor separado. Editor em trilhas com níveis:
enunciado/referência à esquerda, solução à direita, verificador
automático + commit ao passar. O código salva sozinho a cada
pausa na digitação (auto-save).

Cada nível tem **4 questões** — cada uma com enunciado passo a
passo (botão "enunciado" no editor), solução e verificador
próprios, e cada PASSOU vira um commit.

Trilha atual:

- **srp** — responsabilidade única (3 níveis × 4 questões)

## Evolução planejada

- [x] **Fase 1 — POO + CLI**
- [x] **Dashboard web básico** (stdlib)
- [ ] **Fase 2 — Banco:** criar `SqliteStorage(Storage)` e trocar no `cli.py`
- [ ] **Fase 3 — API:** FastAPI expondo roadmap/sessões
- [ ] **Fase 4 — Front:** dashboard visual completo
