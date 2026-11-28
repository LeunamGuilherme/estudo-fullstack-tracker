import argparse
import sys
from datetime import date
from pathlib import Path

from .models import JournalEntry, Status, StudySession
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

    print(f"\nProgresso:  {_progress_bar(roadmap.progress)} "
          f"{roadmap.progress:.0%} ({roadmap.done_count}/{len(roadmap.topics)} tópicos)")
    print(f"Estudo:     {total_min // 60}h{total_min % 60:02d} total | "
          f"{week_min // 60}h{week_min % 60:02d} esta semana | {len(sessions)} sessões")

    current = roadmap.current()
    if current:
        print(f"Foco atual: {current.title} ({current.phase})")
    print()


def cmd_roadmap(storage: JsonStorage) -> None:
    roadmap = storage.load_roadmap()
    for phase in roadmap.phases():
        topics = roadmap.by_phase(phase)
        done = sum(1 for t in topics if t.status is Status.CONCLUIDO)
        print(f"\n{phase} ({done}/{len(topics)})")
        for t in topics:
            print(f"  {ICONS[t.status]} {t.id:>2}. {t.title}")
    print()


def _set_status(storage: JsonStorage, topic_id: int, status: Status) -> None:
    roadmap = storage.load_roadmap()
    topic = roadmap.find(topic_id)
    if topic is None:
        print(f"Tópico {topic_id} não existe. Veja os ids com: python main.py roadmap")
        sys.exit(1)
    topic.mark(status)
    storage.save_roadmap(roadmap)
    print(f"{ICONS[status]} {topic.title}")


def cmd_log(storage: JsonStorage, args: argparse.Namespace) -> None:
    topic_title = None
    if args.topic is not None:
        topic = storage.load_roadmap().find(args.topic)
        if topic is None:
            print(f"Tópico {args.topic} não existe.")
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
    sub.add_parser("roadmap", help="lista fases e tópicos")

    s = sub.add_parser("start", help="marca tópico como em andamento")
    s.add_argument("id", type=int)

    d = sub.add_parser("done", help="marca tópico como concluído")
    d.add_argument("id", type=int)

    l = sub.add_parser("log", help="registra sessão de estudo em minutos")
    l.add_argument("minutes", type=int)
    l.add_argument("-t", "--topic", type=int, help="id do tópico")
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
    elif args.command == "start":
        _set_status(storage, args.id, Status.EM_ANDAMENTO)
    elif args.command == "done":
        _set_status(storage, args.id, Status.CONCLUIDO)
    elif args.command == "log":
        cmd_log(storage, args)
    elif args.command == "note":
        cmd_note(storage, args.text)
    elif args.command == "journal":
        cmd_journal(storage, args.last)
