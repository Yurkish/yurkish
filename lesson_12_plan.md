# Занятие 12. Git и отладка: от изменения до исправления

**Формат:** практическое занятие в терминале и IDE с учебным репозиторием
`lesson_12_starter`.
**Длительность:** 90 минут.
**Соответствие РПД:** темы 10–11.
**Результаты обучения:** ППК-Р1 (разработка и отладка программного кода),
ППК-Р6 (участие в промышленной разработке ПО).
**Среда:** Python 3.11/3.12, Git 2.30+, VS Code или PyCharm, терминал
PowerShell/CMD, браузер и аккаунт GitHub/GitLab (по возможности).

**Состав материалов:**

| Файл | Назначение |
|---|---|
| `lesson_12_plan.md` | Методический план: цели, тайминг, теория, задания, критерии |
| `lesson_12_run_sheet.md` | Сценарий занятия: команды, ожидаемые выводы, ответы |
| `lesson_12_starter/` | Учебный проект с ошибками и тестами |
| `lesson_12_bisect_demo.py` | Генератор полигона для `git bisect` |

## Ключевая идея

Git и отладка решают одну задачу — **управление изменениями**:

| Инструмент         | Вопрос, на который отвечает                     |
| ------------------ | ----------------------------------------------- |
| `Git`              | Что и когда изменилось? Кто и зачем это сделал? |
| `traceback`        | Где именно сломалось?                           |
| `Отладчик`         | Почему состояние стало таким?                   |
| `logging`          | Что происходило до ошибки?                      |
| `Обработка ошибок` | Что делать пользователю и программе дальше?     |

Сквозной сюжет занятия: в учебном проекте `grade-report` есть ошибки.
Студент воспроизводит сбой, читает traceback, локализует причину,
исправляет код в отдельной ветке, добавляет логирование, фиксирует
изменения коммитом, отправляет ветку в удалённый репозиторий и оформляет
pull request. В конце Git-история и логи вместе объясняют, что произошло.

## Планируемые результаты

После занятия студент:

- объясняет, зачем нужна система контроля версий и чем Git отличается от
  «копирования папки в `final_v2`»;
- различает рабочую директорию, индекс и репозиторий; использует
  `status`, `add`, `commit`, `diff`, `log`;
- создаёт ветку, переключается между ветками, выполняет merge и разрешает
  конфликт;
- связывает локальный репозиторий с удалённым, выполняет `push`/`pull`,
  создаёт pull request и описывает его по регламенту;
- читает traceback снизу вверх, находит последний кадр в своём коде,
  отличает `SyntaxError` от ошибки времени выполнения;
- использует `print`/f-string, `breakpoint()`/pdb и отладчик IDE;
- настраивает `logging`, выбирает уровни, пишет сообщения с контекстом,
  использует `logger.exception`;
- обрабатывает ожидаемые ошибки на границе приложения, сохраняет причину
  через `raise ... from` и возвращает корректный код завершения;
- диагностирует типовые проблемы запуска: не то окружение, отсутствующий
  пакет, затенение модуля, неверный способ запуска.

## Тайминг

| Время | Блок | Минут | Содержание |
|---|---|---:|---|
| 0–4 | Организация | 4 | Сценарий, цели, проверка инструментов |
| 4–17 | Git: модель и локальный цикл | 13 | Три области, `init/config/status/add/commit/diff/log`, `.gitignore` |
| 17–30 | Ветки, merge и конфликт | 13 | `switch -c`, fast-forward, three-way, разрешение конфликта |
| 30–39 | Удалённый репозиторий и PR | 9 | `remote`, `push`, `fetch/pull`, PR, review, protected main |
| 39–51 | Чтение traceback | 12 | Анатомия, цепочки исключений, типовые ошибки |
| 51–62 | Отладка | 11 | `print`, `breakpoint()`/pdb, IDE, гипотезы |
| 62–73 | Логирование и обработка ошибок | 11 | Уровни, `getLogger`, handlers, `logger.exception`, границы |
| 73–81 | Диагностика запуска и зависимостей | 8 | `sys.executable`, venv, `pip`, `ModuleNotFoundError` |
| 81–86 | Интеграция | 5 | Коммит, push, PR, проверка критериев |
| 86–90 | Итоги | 4 | Exit-ticket, домашнее задание |

> **Если времени меньше:** блок 3 (remote/PR) можно сократить до демонстрации
> преподавателя, а блок 8 — перенести в домашнее задание. Нельзя сокращать
> блоки 1, 2, 4 и 6: без них не собирается минимальный workflow.
>
> **Минимальный маршрут для слабой группы:** локальный цикл Git (init →
> add → commit → branch → merge), один конфликт, traceback, `logging` и
> один сценарий диагностики. Remote/PR, `git bisect` и полный рефакторинг
> уходят в домашнее задание.

## Учебный проект

```
lesson_12_starter/
├── .gitignore
├── README.md
├── requirements.txt
├── data/
│   ├── grades.csv      # корректные данные
│   ├── broken.csv      # оценка "н/д"
│   └── commas.csv      # разделитель "," вместо ";"
├── src/
│   ├── __init__.py
│   └── report.py       # намеренно содержит ошибки
└── tests/
    ├── __init__.py
    └── test_report.py  # 5 тестов: 2 проходят, 3 падают
```

Проверка исходного состояния:

```bash
python -m unittest discover -s tests -v
```

Ожидаемо: `Ran 5 tests`, `FAILED (errors=3)`.

Три сбоя проекта:

1. `ZeroDivisionError` — `average([])` делит на длину пустого списка.
2. `ValueError` — `int("н/д")` в `data/broken.csv`.
3. `KeyError` — `csv.DictReader` с неверным разделителем в `data/commas.csv`.

Плюс отсутствие логирования и «сырой» traceback при `FileNotFoundError`.

## Блок 0. Организация (4 мин)

1. Показать два файла: `report_v1.py`, `report_final_final.py` — спросить,
   чем это плохо.
2. Сформулировать три вопроса: «что изменилось?», «где сломалось?»,
   «почему?».
3. Проверить инструменты:

```bash
git --version
python --version
```

4. Объявить правила: в домашней папке `git init` не запускаем; секреты и
   `.venv` в репозиторий не добавляем; чужие ветки не переписываем.

## Блок 1. Git: модель и локальный цикл (13 мин)

### 1.1. Зачем Git (3 мин)

- Резервная копия не равна версии: непонятно, что и зачем изменилось.
- Git хранит **снимки** проекта и историю коммитов; каждый коммит
  неизменяем и имеет хеш.
- Ветка — это подвижный указатель на коммит, а не копия папки.
- `HEAD` — указатель на текущую ветку/коммит.
- Распределённость: у каждого полная история; удалённый репозиторий нужен
  для обмена, а не для «главной копии».

### 1.2. Три области (3 мин)

```
рабочая директория --git add--> индекс (staging) --git commit--> .git (HEAD)
        <--git restore--          <--git restore --staged--
```

| Область | Что там | Команда просмотра |
|---|---|---|
| Рабочая директория | Текущие файлы | `git status`, `git diff` |
| Индекс | То, что войдёт в следующий коммит | `git diff --staged` |
| Репозиторий | История коммитов | `git log`, `git show` |

`git status` — главная команда: она подсказывает следующий шаг.

### 1.3. Локальный цикл (5 мин)

```bash
cd lesson_12_starter
git init -b main
git config user.name "Имя Фамилия"
git config user.email "student@example.com"

git status
git add .
git status
git commit -m "chore: initial grade-report project"
git log --oneline --decorate --graph --all
```

Показать:

```bash
git diff                 # рабочая директория vs индекс
git diff --staged        # индекс vs HEAD
git show HEAD            # последний коммит целиком
```

Упражнение: изменить строку в `README.md`, посмотреть `git diff`,
вернуть файл через `git restore README.md`. Затем изменить снова,
добавить в индекс и убрать из индекса через `git restore --staged`.

### 1.4. Гигиена коммита (2 мин)

- Один коммит — одна логическая причина изменения.
- Сообщение в императиве: `fix: handle empty group`, `docs: describe CSV
  format`, `test: cover invalid grade`.
- Тело коммита отвечает на «почему», а не «что» (что видно в diff).
- Не коммитить: `.venv/`, `__pycache__/`, `*.log`, `.env`, секреты,
  большие данные, настройки IDE.
- `.gitignore` действует только на неотслеживаемые файлы; уже добавленный
  файл убирают через `git rm --cached <file>`.

## Блок 2. Ветки, merge и конфликт (13 мин)

### 2.1. Ветка — это указатель (2 мин)

```bash
git branch
git switch -c docs/version-a
git switch main
git switch -
```

Ветка создаётся мгновенно, потому что это ссылка на коммит. Переключение
меняет файлы в рабочей директории.

### 2.2. Слияние (4 мин)

- **Fast-forward:** `main` не двигался, Git просто переносит указатель.
- **Three-way merge:** обе ветки имеют свои коммиты, Git создаёт merge-
  коммит с двумя родителями.
- `git merge --no-ff` сохраняет факт слияния явно.
- `git log --graph --oneline --all` показывает структуру.

```bash
# на ветке docs/version-a
# в README.md: **Версия:** 1.0 -> **Версия:** 1.1 (ветка A)
git commit -am "docs: version 1.1"

git switch main
git merge --no-ff docs/version-a -m "merge: add version notes"
git branch -d docs/version-a
```

### 2.3. Конфликт (5 мин)

Сценарий: две ветки меняют одну строку `**Версия:** ...` в `README.md`.

```bash
git switch -c docs/version-b
# в README.md: **Версия:** 1.1 -> **Версия:** 1.2 (ветка B)
git commit -am "docs: version 1.2"

git switch main
# в README.md: **Версия:** 1.1 -> **Версия:** 1.1 (main)
git commit -am "docs: main version note"

git merge docs/version-b
```

Ожидаемо:

```
Auto-merging README.md
CONFLICT (content): Merge conflict in README.md
Automatic merge failed; fix conflicts and then commit the result.
```

В файле появляются маркеры:

```
<<<<<<< HEAD
**Версия:** 1.1 (main)
=======
**Версия:** 1.2 (ветка B)
>>>>>>> docs/version-b
```

Порядок действий:

1. Понять, какое поведение правильное (обычно нужно объединить оба смысла,
   а не выбрать «своё»).
2. Удалить маркеры, оставить итоговый текст.
3. `git add README.md`
4. `git commit -m "merge: reconcile version notes"`
5. `git log --graph --oneline --all`

Аварийный выход до коммита: `git merge --abort`.

### 2.4. Регламент ветвления (2 мин)

- `main` защищена, напрямую не пушим.
- Ветка живёт недолго и решает одну задачу: `fix/empty-group`,
  `feature/logging`, `docs/readme`.
- Перед PR — синхронизация с `main` (`git fetch`, `git merge origin/main`
  или `git rebase origin/main` — выбрать один стиль в команде).
- Конфликт — нормальная ситуация, а не ошибка.

## Блок 3. Удалённый репозиторий и pull request (9 мин)

> В аудитории достаточно демонстрации на одном подготовленном аккаунте;
> студенты повторяют push/PR дома. Если сети нет — используйте локальный
> bare-репозиторий из 3.3.

### 3.1. Remote (4 мин)

```bash
git remote add origin https://github.com/<user>/grade-report.git
git remote -v
git push -u origin main
git branch -vv
```

- `origin` — имя удалённого репозитория по умолчанию, не «магия».
- `-u` связывает локальную ветку с удалённой: дальше достаточно `git push`.
- `git fetch` скачивает изменения, но не меняет рабочую директорию.
- `git pull` = `fetch` + `merge` (или `rebase`); для линейной истории
  используйте `git pull --ff-only`.

```bash
git fetch origin
git log --oneline --graph --all
git pull --ff-only
```

### 3.2. Pull request (3 мин)

PR — это не команда Git, а **регламент**: предложение изменений,
обсуждение, проверки и слияние.

Жизненный цикл:

1. Ветка от актуальной `main`.
2. Коммиты с осмысленными сообщениями.
3. `git push -u origin fix/empty-group`.
4. «Compare & pull request» в GitHub/GitLab.
5. Описание: что, зачем, как проверить, риски.
6. CI-проверки, review, исправления.
7. Merge (merge commit / squash), удаление ветки.
8. `git switch main && git pull --ff-only && git branch -d fix/empty-group`.

Шаблон описания:

```markdown
## Что
Исправлен расчёт среднего балла для пустой группы.

## Зачем
`average([])` падал с `ZeroDivisionError`; отчёт не строился.

## Как проверить
1. `python -m unittest discover -s tests -v`
2. `python -m src.report data/broken.csv` — код 0, плохая группа пропущена
3. `python -m src.report data/nope.csv` — код 2, без traceback

## Риски
Группы с полностью некорректными данными теперь пропускаются;
это поведение согласовано с заказчиком.
```

Правила review: маленький PR, один смысл, без «попутных» рефакторингов,
без секретов, понятные сообщения. Автор не сливает свой PR без проверки,
если это принято в команде.

### 3.3. Fallback без сети (2 мин)

Если нет доступа к GitHub/GitLab, PR имитируется локально:

```bash
git init --bare ../grade-report.git
git remote add origin ../grade-report.git
git push -u origin main
git clone ../grade-report.git ../grade-report-review
```

Ветку пушим в тот же bare-репозиторий, а описание PR пишем в
`PULL_REQUEST.md` или показываем через `git request-pull`.

## Блок 4. Чтение traceback (12 мин)

### 4.1. Анатомия (4 мин)

Запустить три сбоя:

```bash
python -m src.report data/nope.csv
python -m src.report data/broken.csv
python -m src.report data/commas.csv
```

Читаем **снизу вверх**:

1. Последняя строка — тип исключения и сообщение. Это ответ на вопрос
   «что именно случилось».
2. Выше — стек вызовов: от точки входа к месту ошибки.
3. Ищем **последний кадр в своём коде**, а не в библиотеке.
4. Кадры `runpy.py`, `unittest/...` — это «обвязка» запуска, их можно
   игнорировать.
5. В Python 3.11+ под подозрительным выражением появляется `^^^^` —
   указатель на конкретную операцию.

Пример:

```
Traceback (most recent call last):
  File "...\src\report.py", line 42, in main
    rows = read_rows(argv[1])
  File "...\src\report.py", line 13, in read_rows
    with open(path, encoding="utf-8", newline="") as stream:
FileNotFoundError: [Errno 2] No such file or directory: 'data/nope.csv'
```

Вывод: ошибка не в `open`, а в том, что `main` передал несуществующий
путь. Исправлять нужно обработку на границе, а не «чинить» `open`.

### 4.2. Цепочки исключений (3 мин)

После добавления `raise ... from` в `average`:

```
ValueError: invalid literal for int() with base 10: 'н/д'

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  ...
ReportError: некорректная оценка: 'н/д'
```

- `raise ... from exc` — явная причина, «direct cause».
- Исключение внутри `except` без `from` даёт «During handling of the above
  exception, another exception occurred» — неявный контекст.
- В логах используйте `logger.exception(...)`, чтобы сохранить обе части.

### 4.3. Карта типовых ошибок (3 мин)

| Исключение | Типичная причина | Что проверить |
|---|---|---|
| `SyntaxError`, `IndentationError` | Опечатка, отступ | Строка и столбец; код не выполнялся |
| `NameError` | Опечатка/нет переменной | Область видимости, импорт |
| `TypeError` | Неверный тип/число аргументов | Сигнатуру, `None`, `int(None)` |
| `ValueError` | Тип верный, значение нет | `int("н/д")`, пустую строку |
| `KeyError` | Нет ключа | Колонки CSV, `dict.get` |
| `IndexError` | Нет индекса | Длину, срезы, пустой список |
| `AttributeError` | Нет атрибута/`None` | `super().__init__`, `None` |
| `FileNotFoundError` | Нет файла/путь | CWD, `pathlib`, абсолютный путь |
| `ModuleNotFoundError` | Нет пакета/не то окружение | `sys.executable`, venv, `pip` |
| `ZeroDivisionError` | Пустой список/ноль | Граничные случаи |
| `UnboundLocalError` | Присваивание после использования | Локальные переменные |

`SyntaxError` возникает **до** выполнения программы: отладчик не поможет,
нужно читать сообщение компилятора.

### 4.4. Приёмы (2 мин)

- `python -X dev script.py` — дополнительные проверки и предупреждения.
- `python -W error script.py` — превратить предупреждения в ошибки.
- `traceback.format_exc()` — traceback строкой (для логов).
- `sys.excepthook` — only для особых случаев, не для обычного приложения.

## Блок 5. Отладка (11 мин)

### 5.1. `print` — быстрый и честный (2 мин)

```python
print(f"{rows=}, {len(rows)=}")
print(f"{row=}, {type(row['grade'])=}")
```

Плюсы: ноль настройки, работает везде.
Минусы: нужно править код, легко забыть удалить, нет уровней и времени.

Правила: печатать **вход и выход** функции, а не всё подряд; использовать
f-string с `=`; после отладки убрать или заменить логированием.

### 5.2. `breakpoint()` и pdb (4 мин)

```python
def average(rows):
    breakpoint()
    ...
```

```bash
python -m src.report data/broken.csv
```

Основные команды pdb:

| Команда | Действие |
|---|---|
| `l` | Показать код вокруг текущей строки |
| `n` | Следующая строка (без захода в вызов) |
| `s` | Шаг внутрь вызова |
| `c` | Продолжить до следующей точки останова |
| `p expr` | Вывести значение выражения |
| `pp expr` | Красивый вывод структуры |
| `w` | Где мы в стеке вызовов |
| `u`, `d` | Вверх/вниз по стеку |
| `q` | Выйти |

`python -m pdb src/report.py data/broken.csv` — запуск под отладчиком без
правки кода.

### 5.3. IDE (3 мин)

В VS Code/PyCharm показать:

- точку останова на строке;
- панель Variables и Watch;
- Call Stack;
- Step Over / Step Into / Step Out;
- условную точку останова (`grade == "н/д"`);
- вычисление выражения в консоли отладчика.

### 5.4. Методика (2 мин)

1. Воспроизвести минимально: один файл, одна команда, один тест.
2. Сформулировать гипотезу: «падает потому, что…».
3. Проверить гипотезу одним изменением/одним запросом к отладчику.
4. Зафиксировать рабочее состояние коммитом до эксперимента.
5. Для поиска регрессии использовать `git log`, `git diff`, `git blame`,
   `git bisect`.

## Блок 6. Логирование и обработка ошибок (11 мин)

### 6.1. Зачем `logging`, а не `print` (2 мин)

| `print` | `logging` |
|---|---|
| Всегда пишет в stdout | Уровни, фильтрация, несколько приёмников |
| Нет времени и источника | Время, модуль, строка, процесс |
| Нужно удалять перед релизом | Управляется настройкой |
| Нельзя включить только ошибки | `WARNING`, `ERROR`, `DEBUG` |

### 6.2. Базовая настройка (3 мин)

```python
import logging
import os

logger = logging.getLogger(__name__)

def configure_logging():
    level_name = os.getenv("LOG_LEVEL", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%H:%M:%S",
    )
```

- `getLogger(__name__)` — имя модуля в каждой строке.
- `basicConfig` вызывается **один раз** в точке входа.
- Если у root уже есть handlers, `basicConfig` ничего не делает — частая
  причина «логи не появились».
- По умолчанию уровень `WARNING`, поэтому `logger.info` без настройки не
  виден.

Уровни: `DEBUG` (10) → `INFO` (20) → `WARNING` (30) → `ERROR` (40) →
`CRITICAL` (50).

### 6.3. Сообщения (2 мин)

```python
logger.debug("читаю файл %s", path)
logger.info("прочитано строк: %d", len(rows))
logger.warning("группа %s пропущена: %s", group, exc)
```

- Используйте `%s`-параметры, а не f-строки: сообщение не форматируется,
  если уровень отключён; проще группировать и фильтровать.
- Не логируйте пароли, токены, полные персональные данные.
- Логируйте идентификаторы, количества, решения и причины.
- `logger.exception("...")` внутри `except` добавляет traceback.
- `logger.error("...", exc_info=True)` — то же, но вручную.

### 6.4. Приёмники и файлы (2 мин)

```python
handler = logging.FileHandler("report.log", encoding="utf-8")
handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
logger.addHandler(handler)
```

Для больших приложений — `RotatingFileHandler`, `dictConfig`, настройка
через YAML/JSON. В библиотеках **не** настраивают root: только
`getLogger(__name__)`.

### 6.5. Обработка ошибок (2 мин)

- Ловите только то, что умеете обработать.
- Ожидаемые ошибки — на границе приложения (CLI, HTTP-обработчик).
- Программные ошибки (`TypeError`, `AttributeError`) лучше не глотать:
  пусть падают в тестах. На границе CLI допустим последний рубеж —
  `logger.exception(...)` и код 1, но не `pass`.
- `except Exception: pass` — антипаттерн: ошибка исчезает вместе с
  контекстом.
- `raise ... from exc` сохраняет причину.
- `finally` — для очистки, `with` — для ресурсов.
- Код завершения: `0` — успех (в том числе если плохая группа пропущена),
  `1` — ошибка данных, после которой отчёт не построен, `2` — ошибка
  использования/окружения (см. проект).

## Блок 7. Диагностика запуска и зависимостей (8 мин)

### 7.1. Каким интерпретатором я запускаю код (2 мин)

```bash
python -c "import sys; print(sys.executable); print(sys.prefix); print(sys.path[:3])"
python -m pip --version
where python      # Windows
which python      # macOS/Linux
```

- `sys.executable` — реальный путь к интерпретатору.
- `sys.prefix` — окружение; для venv отличается от базового.
- IDE может запускать код **другим** интерпретатором, чем терминал.

### 7.2. Пакеты (2 мин)

```bash
python -m pip list
python -m pip show requests
python -m pip check
python -m pip install -r requirements.txt
```

- `python -m pip` надёжнее, чем просто `pip`: гарантирует, что пакет
  ставится в тот же интерпретатор.
- `pip check` показывает конфликты зависимостей.
- `pip freeze > requirements.txt` фиксирует точные версии.

### 7.3. Типовые сценарии (4 мин)

| Симптом | Причина | Проверка/лечение |
|---|---|---|
| `ModuleNotFoundError: No module named 'requests'` | Пакет не установлен или не в том окружении | `sys.executable`, `python -m pip install requests` |
| `ModuleNotFoundError: No module named 'src'` | Запуск не из корня проекта | `cd` в корень, `python -m src.report` |
| `ImportError: cannot import name 'X'` | Старая версия пакета, циклический импорт | `pip show`, обновить, разорвать цикл |
| Импортируется не тот модуль | Файл `logging.py`/`csv.py` в проекте затеняет stdlib | `print(logging.__file__)`, переименовать файл |
| `SyntaxError` при запуске | Опечатка/отступ | Читать строку и столбец; `python -m py_compile` |
| Код работает в терминале, но не в IDE | Разные интерпретаторы/рабочие директории | Выбрать venv в IDE, проверить CWD |
| `pip` ставит не туда | Несколько Python в системе | `python -m pip`, `where python` |

## Блок 8. Интеграция (5 мин)

Студенты (или преподаватель как демонстрация):

```bash
git switch -c fix/robust-report
# правки src/report.py: логирование, обработка ошибок, тесты
python -m unittest discover -s tests -v
python -m src.report data/grades.csv
python -m src.report data/broken.csv
python -m src.report data/nope.csv
git diff
git add src/report.py
git commit -m "fix: handle empty and invalid grade data"
git push -u origin fix/robust-report
```

> В аудитории применяем готовый код из приложения C run-sheet целиком, а
> не набираем его заново: 5 минут хватает только на демонстрацию diff,
> запуск проверок и коммит. Полный набор правок студенты повторяют дома.

Затем — PR по шаблону. Если remote недоступен, ветка остаётся локальной,
а описание PR пишется в `PULL_REQUEST.md`.

Критерий готовности:

- `git status` чистый;
- 5 тестов проходят;
- успешный запуск — код 0, нет файла — код 2 без traceback, плохая
  группа — предупреждение в логе и код 0;
- в истории есть ветка и merge/PR;
- в PR описано, как проверять.

## Exit-ticket (устно или в чате)

1. Чем `git add` отличается от `git commit`? Назовите три области Git.
2. Почему исправление делают в отдельной ветке, а не в `main`?
3. Что означает последняя строка traceback? Где искать «свой» кадр?
4. Почему `logger.info(...)` может не появиться в выводе? Как исправить?
5. Чем `logger.exception(...)` отличается от `logger.error(...)`?
6. Почему `except Exception: pass` опасен? Как сохранить причину ошибки?

## Домашнее задание

### BASE (обязательно)

1. **Репозиторий.** Довести `lesson_12_starter` до состояния:
   - не менее 5 осмысленных коммитов;
   - ветка `fix/robust-report` и merge (или PR);
   - `.gitignore` исключает `.venv/`, `__pycache__/`, `*.log`;
   - `git status` чистый.
2. **Исправление.** Реализовать требования из `README.md`:
   - `ReportError` для пустых и некорректных данных;
   - `build_report` пропускает плохую группу с `WARNING`;
   - `main` возвращает 2/1/0 и не показывает traceback;
   - все 5 тестов проходят.
3. **Логирование.** Формат `время | уровень | модуль | сообщение`,
   уровень из `LOG_LEVEL`; `logger.exception` для непредвиденной ошибки.
4. **PR.** Описание по шаблону «что / зачем / как проверить / риски»;
   скриншот или текст вывода проверок.

### PRO (по желанию)

1. `git bisect`: найти коммит, который внёс регрессию, с помощью
   `git bisect run python -m unittest`; приложить лог. Готовый полигон
   создаёт `lesson_12_bisect_demo.py` (см. приложение E run-sheet).
2. `git blame`/`git log -S`: объяснить, когда и зачем появилась строка
   `int(row["grade"])`.
3. Добавить `RotatingFileHandler` и структурированный JSON-лог.
4. Воспроизвести и описать диагностику `ModuleNotFoundError`:
   не то окружение, затенение модуля, запуск не из корня.
5. Написать короткий «incident report»: симптом, traceback, гипотеза,
   проверка, причина, исправление, профилактика.

## Критерии оценивания

| Уровень | Что достаточно |
|---|---|
| «зачёт» | BASE: тесты, чистый статус, 5+ коммитов, ветка/merge, PR |
| «хорошо» | BASE + осмысленные сообщения коммитов + логи с контекстом |
| «отлично» | BASE + PRO (bisect/blame/диагностика/incident report) |

## Типичные ошибки преподавателя и студента

| Ошибка | Как избежать |
|---|---|
| `git init` в домашней папке | Работать в `lesson_12_starter` |
| Коммит `.venv` | Проверить `git status` до `git add` |
| `git add .` вслепую | Сначала `git status`, потом `git add -p` |
| Конфликт «решён» удалением чужого кода | Понять оба изменения, обсудить с автором |
| `git push --force` в общую ветку | Не делать; force только в личной ветке |
| Логи не видны | Проверить уровень, `basicConfig`, handlers |
| `except Exception: pass` | Логировать и пробрасывать/возвращать код |
| Отладка «случайными правками» | Гипотеза → проверка → коммит |

## Источники

- `РПД_Системы_программирования_Python.docx` — темы 10–11, ППК-Р1,
  ППК-Р6.
- Pro Git book (рус.): <https://git-scm.com/book/ru/v2>.
- Git documentation: <https://git-scm.com/doc>.
- GitHub Docs: <https://docs.github.com/>.
- Python docs: `logging`, `traceback`, `pdb`, `sys`, `unittest` —
  <https://docs.python.org/3/>.
- `w1.txt` — структура проекта, `.gitignore`, venv.
- `week4.txt` — исключения, `try/except/finally`.
- `week7.txt` — файлы, CSV/JSON, traceback.
- `lesson_12_starter/` — учебный проект и тесты.
- `lesson_12_bisect_demo.py` — генератор полигона для `git bisect`.
