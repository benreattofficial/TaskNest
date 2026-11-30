#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""TaskNest, a small offline command-line task tracker."""

import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import sqlite3
import sys


APP_NAME = "tasknest"


def database_path():
    """Return TaskNest's database path, following the XDG Base Directory spec."""
    data_home = os.environ.get("XDG_DATA_HOME")
    if data_home:
        candidate = Path(data_home).expanduser()
        if candidate.is_absolute():
            return candidate / APP_NAME / "tasks.db"
    return Path.home() / ".local" / "share" / APP_NAME / "tasks.db"


@contextmanager
def connect():
    path = database_path()
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.chmod(path.parent, 0o700)
    connection = sqlite3.connect(str(path))
    try:
        with connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL CHECK (length(trim(title)) > 0),
                    completed INTEGER NOT NULL DEFAULT 0 CHECK (completed IN (0, 1))
                )
                """
            )
            os.chmod(path, 0o600)
            yield connection
    finally:
        connection.close()


def add_task(title):
    with connect() as connection:
        cursor = connection.execute(
            "INSERT INTO tasks (title) VALUES (?)", (title.strip(),)
        )
        return cursor.lastrowid


def list_tasks():
    with connect() as connection:
        return connection.execute(
            "SELECT id, title, completed FROM tasks ORDER BY id"
        ).fetchall()


def set_completed(task_id):
    with connect() as connection:
        cursor = connection.execute(
            "UPDATE tasks SET completed = 1 WHERE id = ?", (task_id,)
        )
        if cursor.rowcount == 0:
            raise ValueError(f"No task with ID {task_id}.")


def remove_task(task_id):
    with connect() as connection:
        cursor = connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        if cursor.rowcount == 0:
            raise ValueError(f"No task with ID {task_id}.")


def positive_id(value):
    try:
        task_id = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError("ID must be a positive number.")
    if task_id < 1:
        raise argparse.ArgumentTypeError("ID must be a positive number.")
    return task_id


def build_parser():
    parser = argparse.ArgumentParser(
        prog="tasknet",
        description="A simple offline task tracker.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    add_parser = commands.add_parser("add", help="add a task")
    add_parser.add_argument("title", help="task description")

    commands.add_parser("list", help="list all tasks")

    done_parser = commands.add_parser("done", help="mark a task as complete")
    done_parser.add_argument("id", type=positive_id, metavar="ID")

    remove_parser = commands.add_parser("remove", help="remove a task")
    remove_parser.add_argument("id", type=positive_id, metavar="ID")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "add" and not args.title.strip():
        parser.error("task description cannot be empty")

    try:
        if args.command == "add":
            task_id = add_task(args.title)
            print(f"Added task {task_id}: {args.title.strip()}")
        elif args.command == "list":
            tasks = list_tasks()
            if not tasks:
                print("No tasks yet. Add one with: tasknet add \"task description\"")
            else:
                for task_id, title, completed in tasks:
                    marker = "x" if completed else " "
                    print(f"[{marker}] {task_id}: {title}")
        elif args.command == "done":
            set_completed(args.id)
            print(f"Completed task {args.id}.")
        elif args.command == "remove":
            remove_task(args.id)
            print(f"Removed task {args.id}.")
    except (OSError, sqlite3.Error, ValueError) as error:
        print(f"tasknet: error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
