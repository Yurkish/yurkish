"""Создаёт учебный репозиторий для демонстрации `git bisect`.

Запуск:
    python lesson_12_bisect_demo.py
    python lesson_12_bisect_demo.py --dir C:\\temp\\bisect_demo --force

Скрипт создаёт историю, в которой тесты сначала проходят, потом ломаются,
а затем несколько коммитов не меняют поведение. `git bisect` находит
коммит, который внёс регрессию.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as stream:
        stream.write(text)


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True)


def commit(repo: Path, message: str) -> None:
    git(repo, "add", "-A")
    git(repo, "commit", "-m", message)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", default="bisect_demo", help="куда создать репозиторий")
    parser.add_argument("--force", action="store_true", help="удалить существующую папку")
    args = parser.parse_args()

    if shutil.which("git") is None:
        print("git не найден в PATH", file=sys.stderr)
        return 1

    repo = Path(args.dir).resolve()
    if repo.exists():
        if not args.force:
            print(f"Папка уже существует: {repo}\nИспользуйте --force, чтобы удалить её.")
            return 2
        shutil.rmtree(repo)
    repo.mkdir(parents=True)

    git(repo, "init", "-b", "main")
    git(repo, "config", "user.name", "Bisect Demo")
    git(repo, "config", "user.email", "bisect@example.com")
    git(repo, "config", "core.autocrlf", "false")

    write(
        repo / "calc.py",
        '"""Простой калькулятор среднего."""\n\n\n'
        "def average(values):\n"
        "    if not values:\n"
        '        raise ValueError("empty values")\n'
        "    return sum(values) / len(values)\n",
    )
    write(
        repo / "test_calc.py",
        "import unittest\n\n"
        "from calc import average\n\n\n"
        "class AverageTests(unittest.TestCase):\n"
        "    def test_average(self):\n"
        "        self.assertEqual(average([4, 5]), 4.5)\n\n"
        "    def test_single(self):\n"
        "        self.assertEqual(average([5]), 5.0)\n\n"
        "    def test_empty(self):\n"
        "        with self.assertRaises(ValueError):\n"
        "            average([])\n\n\n"
        'if __name__ == "__main__":\n'
        "    unittest.main()\n",
    )
    commit(repo, "feat: add average calculator")
    git(repo, "tag", "v1")

    write(
        repo / "README.md",
        "# bisect-demo\n\n"
        "Учебный репозиторий для `git bisect`.\n\n"
        "```bash\npython -m unittest -q\n```\n",
    )
    commit(repo, "docs: add README")

    write(
        repo / "calc.py",
        '"""Простой калькулятор среднего."""\n\n\n'
        "def average(values):\n"
        "    if not values:\n"
        '        raise ValueError("empty values")\n'
        "    return round(sum(values) / len(values), 0)\n",
    )
    commit(repo, "refactor: simplify average")

    write(
        repo / "README.md",
        "# bisect-demo\n\n"
        "Учебный репозиторий для `git bisect`.\n\n"
        "Запуск тестов:\n\n"
        "```bash\npython -m unittest -q\n```\n\n"
        "Первый хороший коммит помечен тегом `v1`.\n",
    )
    commit(repo, "docs: describe test command")

    write(
        repo / ".gitignore",
        "__pycache__/\n*.py[cod]\n.venv/\n",
    )
    commit(repo, "chore: ignore Python cache")

    print(f"Создан репозиторий: {repo}")
    print("\nПроверка текущего состояния:")
    print(f"  cd \"{repo}\"")
    print("  python -m unittest -q        # ожидаемо: FAILED")
    print("  git log --oneline --all")
    print("\nПоиск регрессии:")
    print("  git bisect start")
    print("  git bisect bad")
    print("  git bisect good v1")
    print("  git bisect run python -m unittest -q")
    print("  git bisect reset")
    print("\nОжидаемо: bisect укажет на коммит 'refactor: simplify average'.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
