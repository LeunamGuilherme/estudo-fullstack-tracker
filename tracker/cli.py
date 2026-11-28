import argparse
import sys
from datetime import date
from pathlib import Path

from .models import JournalEntry, Roadmap, Status, StudySession, Topic
from .storage import JsonStorage

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

ICONS = {
    Status.PENDENTE: "[ ]",
    Status.EM_ANDAMENTO: "[~]",
    Status.CONCLUIDO: "[x]",
}


def _progress_bar(ratio: float, width: int = 20) -> str:
    filled = round(ratio * width)
    return "#" * filled + "-" * (width - filled)


def _find_or_exit(storage: JsonStorage, topic_id: int) -> tuple[Roadmap, Topic]:
    roadmap = storage.load_roadmap()
    topic = roadmap.find(topic_id)
    if topic is None:
        print(f"Módulo {topic_id} não existe. Veja os ids com: python main.py roadmap")
        sys.exit(1)
    return roadmap, topic


def _print_topic(topic: Topic) -> None:
    print(f"{ICONS[topic.status]} {topic.title} "
          f"({topic.lessons_done}/{topic.lessons_total})")


def cmd_status(storage: JsonStorage) -> None:
    roadmap = storage.load_roadmap()
    sessions = storage.load_sessions()

    total_min = sum(s.minutes for s in sessions)
    today = date.today().isocalendar()[:2]
    week_min = sum(
        s.minutes
        for s in sessions
        if date.fromisoformat(s.date).isocalendar()[:2] == today
    )

    print(f"\nProgresso:  {_progress_bar(roadmap.progress)} {roadmap.progress:.0%} "
          f"({roadmap.lessons_done}/{roadmap.lessons_total} lições)")
    print(f"Módulos:    {roadmap.done_count}/{len(roadmap.topics)} concluídos")
    print(f"Estudo:     {total_min // 60}h{total_min % 60:02d} total | "
          f"{week_min // 60}h{week_min % 60:02d} esta semana | {len(sessions)} sessões")

    current = roadmap.current()
    if current:
        print(f"Foco atual: {current.title} ({current.phase}) "
              f"— {current.lessons_done}/{current.lessons_total}")
    print()


def cmd_roadmap(storage: JsonStorage) -> None:
    roadmap = storage.load_roadmap()
    for phase in roadmap.phases():
        topics = roadmap.by_phase(phase)
        done = sum(1 for t in topics if t.status is Status.CONCLUIDO)
        print(f"\n{phase} ({done}/{len(topics)})")
        for t in topics:
            print(f"  {ICONS[t.status]} {t.id:>2}. {t.title}  "
                  f"{t.lessons_done}/{t.lessons_total}")
    print()


def cmd_tick(storage: JsonStorage, topic_id: int) -> None:
    roadmap, topic = _find_or_exit(storage, topic_id)
    topic.tick()
    storage.save_roadmap(roadmap)
    _print_topic(topic)


def cmd_done(storage: JsonStorage, topic_id: int) -> None:
    roadmap, topic = _find_or_exit(storage, topic_id)
    topic.complete()
    storage.save_roadmap(roadmap)
    _print_topic(topic)


def cmd_progress(storage: JsonStorage, topic_id: int, lessons_done: int) -> None:
    roadmap, topic = _find_or_exit(storage, topic_id)
    topic.set_progress(lessons_done)
    storage.save_roadmap(roadmap)
    _print_topic(topic)


def cmd_log(storage: JsonStorage, args: argparse.Namespace) -> None:
    topic_title = None
    if args.topic is not None:
        topic = storage.load_roadmap().find(args.topic)
        if topic is None:
            print(f"Módulo {args.topic} não existe.")
            sys.exit(1)
        topic_title = topic.title

    session = StudySession(
        date=date.today().isoformat(),
        minutes=args.minutes,
        note=args.note,
        topic=topic_title,
    )
    storage.add_session(session)
    print(f"Sessão registrada: {args.minutes} min"
          + (f" em {topic_title}" if topic_title else ""))


def cmd_note(storage: JsonStorage, text: str) -> None:
    storage.add_journal_entry(JournalEntry(date=date.today().isoformat(), text=text))
    print("Anotação salva no diário.")


def cmd_journal(storage: JsonStorage, last: int) -> None:
    entries = storage.load_journal()[-last:]
    if not entries:
        print("Diário vazio. Use: python main.py note \"o que aprendi hoje\"")
        return
    for e in entries:
        print(f"{e.date}  {e.text}")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="evolve", description="Tracker de evolução nos estudos"
    )
    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("status", help="resumo do progresso")
    sub.add_parser("roadmap", help="lista fases e módulos")

    t = sub.add_parser("tick", help="conclui +1 lição do módulo")
    t.add_argument("id", type=int)

    g = sub.add_parser("progress", help="define quantas lições estão concluídas")
    g.add_argument("id", type=int)
    g.add_argument("n", type=int)

    d = sub.add_parser("done", help="conclui o módulo inteiro")
    d.add_argument("id", type=int)

    l = sub.add_parser("log", help="registra sessão de estudo em minutos")
    l.add_argument("minutes", type=int)
    l.add_argument("-t", "--topic", type=int, help="id do módulo")
    l.add_argument("-n", "--note", default="", help="observação da sessão")

    n = sub.add_parser("note", help="salva anotação no diário")
    n.add_argument("text")

    j = sub.add_parser("journal", help="mostra últimas anotações")
    j.add_argument("--last", type=int, default=10)

    return p


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    args = build_parser().parse_args()
    storage = JsonStorage(DATA_DIR)

    if args.command == "status":
        cmd_status(storage)
    elif args.command == "roadmap":
        cmd_roadmap(storage)
    elif args.command == "tick":
        cmd_tick(storage, args.id)
    elif args.command == "progress":
        cmd_progress(storage, args.id, args.n)
    elif args.command == "done":
        cmd_done(storage, args.id)
    elif args.command == "log":
        cmd_log(storage, args)
    elif args.command == "note":
        cmd_note(storage, args.text)
    elif args.command == "journal":
        cmd_journal(storage, args.last)
