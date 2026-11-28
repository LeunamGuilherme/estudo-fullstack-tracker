# evolve — tracker de evolução nos estudos

Projeto pessoal pra acompanhar minha jornada no roadmap full-stack.
Escrito em Python puro (stdlib), com POO — porque é a fase atual do roadmap.

## Uso

```bash
python main.py status            # resumo: progresso, horas, foco atual
python main.py roadmap           # fases e tópicos com status
python main.py start 5           # marca tópico 5 como "em andamento"
python main.py done 5            # marca tópico 5 como concluído
python main.py log 90 -t 5 -n "estudei herança"   # registra sessão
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

## Evolução planejada

- [x] **Fase 1 — POO + CLI** (agora)
- [ ] **Fase 2 — Banco:** criar `SqliteStorage(Storage)` e trocar no `cli.py`
- [ ] **Fase 3 — API:** FastAPI expondo roadmap/sessões
- [ ] **Fase 4 — Front:** dashboard visual da evolução
