import csv
import json
from pathlib import Path
from datetime import datetime
import shutil
from tkinter import messagebox

from interface import (
    show_title,
    show_success,
    show_error,
    show_warning
)

DATA_FILE = Path(__file__).resolve().parent / "data" / "schedule.json"

schedule = []


def load_schedule():
    global schedule

    if DATA_FILE.exists():
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            schedule = json.load(file)



def save_schedule():
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(schedule, file, ensure_ascii=False, indent=4)

    backup_folder = Path(__file__).resolve().parent / "backups"
    backup_folder.mkdir(exist_ok=True)

    backup_file = backup_folder / "schedule_auto_backup.json"

    shutil.copy2(DATA_FILE, backup_file)



def add_lesson():
    show_title("ДОБАВЛЕНИЕ ЗАНЯТИЯ")

    day = input(
        "Введите день недели (например, Понедельник): "
    ).strip().capitalize()

    valid_days = [
        "Понедельник",
        "Вторник",
        "Среда",
        "Четверг",
        "Пятница",
        "Суббота",
        "Воскресенье"
    ]

    if day not in valid_days:
        show_error("Такого дня недели нет.")
        return

    time = input(
        "Введите время занятия (например, 08:30): "
    ).strip()

    try:
        datetime.strptime(time, "%H:%M")
    except ValueError:
        show_error(
            "Неверное время. Используйте формат ЧЧ:ММ, "
            "например 08:30."
        )
        return

    subject = input("Введите название предмета: ").strip()

    if not subject:
        show_error("Название предмета не может быть пустым.")
        return
    
    for lesson in schedule:
        if (
            lesson["day"] == day
            and lesson["time"] == time
        ):
            show_error(
                "На этот день и время занятие уже добавлено."
            )
            return


    lesson = {
        "day": day,
        "time": time,
        "subject": subject
    }

    schedule.append(lesson)
    save_schedule()

    show_success("Занятие успешно добавлено!")


def show_schedule():
    if not schedule:
        show_warning("Расписание пока пустое.")
        return

    weekdays = [
        "Понедельник",
        "Вторник",
        "Среда",
        "Четверг",
        "Пятница",
        "Суббота",
        "Воскресенье"
    ]

    show_title("МОЁ РАСПИСАНИЕ")

    for day in weekdays:
        lessons = [
            lesson for lesson in schedule
            if lesson.get("day", "").lower() == day.lower()
        ]

        if lessons:
            print(f"\n📅 {day.upper()}")

            lessons.sort(key=lambda lesson: lesson["time"])

            for lesson in lessons:
                print(
                    f"  {lesson['time']} — "
                    f"{lesson['subject']}"
                )


def show_schedule_by_day():
    if not schedule:
        show_warning("Расписание пока пустое.")
        return

    day = input(
        "Введите день недели (например, Понедельник): "
    ).strip().lower()

    if not day:
        show_error("День недели не может быть пустым.")
        return

    found_lessons = [
        lesson for lesson in schedule
        if lesson.get("day", "").lower() == day
    ]

    if not found_lessons:
        show_warning("На этот день занятий нет.")
        return

    found_lessons.sort(key=lambda lesson: lesson["time"])

    show_title(f"РАСПИСАНИЕ: {day.upper()}")

    for number, lesson in enumerate(found_lessons, start=1):
        print(f"{number}. {lesson['time']} — {lesson['subject']}")


def delete_lesson():
    if not schedule:
        show_warning("Расписание пока пустое.")
        return

    show_schedule()

    try:
        day = input(
            "\nВведите день недели удаляемого занятия: "
        ).strip().lower()

        day_lessons = [
            lesson for lesson in schedule
            if lesson.get("day", "").lower() == day
        ]

        if not day_lessons:
            show_warning("На этот день занятий нет.")
            return

        day_lessons.sort(key=lambda lesson: lesson["time"])

        for number, lesson in enumerate(day_lessons, start=1):
            print(f"{number}. {lesson['time']} — {lesson['subject']}")

        number = int(input("Введите номер занятия для удаления: "))

        if number < 1 or number > len(day_lessons):
            show_error("Такого номера нет.")
            return

        lesson_to_delete = day_lessons[number - 1]
        schedule.remove(lesson_to_delete)
        save_schedule()

        show_success("Занятие удалено!")

    except ValueError:
        show_error("Введите номер цифрами.")

def delete_day_schedule():
    if not schedule:
        show_warning("Расписание пока пустое.")
        return

    show_title("ОЧИСТКА РАСПИСАНИЯ ЗА ДЕНЬ")

    day = input(
        "Введите день недели: "
    ).strip().capitalize()

    valid_days = [
        "Понедельник",
        "Вторник",
        "Среда",
        "Четверг",
        "Пятница",
        "Суббота",
        "Воскресенье"
    ]

    if day not in valid_days:
        show_error("Такого дня недели нет.")
        return

    day_lessons = [
        lesson for lesson in schedule
        if lesson["day"] == day
    ]

    if not day_lessons:
        show_warning("На этот день занятий нет.")
        return

    print(f"\nНайдено занятий: {len(day_lessons)}")

    confirm = input(
        "Вы действительно хотите удалить все занятия? (да/нет): "
    ).strip().lower()

    if confirm != "да":
        show_warning("Удаление отменено.")
        return

    for lesson in day_lessons:
        schedule.remove(lesson)

    save_schedule()
    show_success("Все занятия за выбранный день удалены!")
    
def search_lessons():
    if not schedule:
        show_warning("Расписание пока пустое.")
        return

    show_title("ПОИСК ЗАНЯТИЙ")

    search = input(
        "Введите название предмета для поиска: "
    ).strip().lower()

    if not search:
        show_error("Введите название предмета.")
        return

    found_lessons = [
        lesson for lesson in schedule
        if search in lesson["subject"].lower()
    ]

    if not found_lessons:
        show_warning("Занятия по этому предмету не найдены.")
        return

    found_lessons.sort(
        key=lambda lesson: (
            [
                "Понедельник", "Вторник", "Среда",
                "Четверг", "Пятница", "Суббота", "Воскресенье"
            ].index(lesson["day"]),
            lesson["time"]
        )
    )

    show_title("РЕЗУЛЬТАТЫ ПОИСКА")

    for number, lesson in enumerate(found_lessons, start=1):
        print(
            f"{number}. {lesson['day']} — "
            f"{lesson['time']} — {lesson['subject']}"
        )

    print(f"\nВсего найдено занятий: {len(found_lessons)}")

def search_lessons():
    if not schedule:
        show_warning("Расписание пока пустое.")
        return

    show_title("ПОИСК ЗАНЯТИЙ")

    search = input(
        "Введите название предмета для поиска: "
    ).strip().lower()

    if not search:
        show_error("Введите название предмета.")
        return

    found_lessons = [
        lesson for lesson in schedule
        if search in lesson["subject"].lower()
    ]

    if not found_lessons:
        show_warning("Занятия по этому предмету не найдены.")
        return

    found_lessons.sort(
        key=lambda lesson: (
            [
                "Понедельник", "Вторник", "Среда",
                "Четверг", "Пятница", "Суббота", "Воскресенье"
            ].index(lesson["day"]),
            lesson["time"]
        )
    )

    show_title("РЕЗУЛЬТАТЫ ПОИСКА")

    for number, lesson in enumerate(found_lessons, start=1):
        print(
            f"{number}. {lesson['day']} — "
            f"{lesson['time']} — {lesson['subject']}"
        )

    print(f"\nВсего найдено занятий: {len(found_lessons)}")


def count_lessons_by_day():
    if not schedule:
        show_warning("Расписание пока пустое.")
        return

    show_title("КОЛИЧЕСТВО ЗАНЯТИЙ")

    weekdays = [
        "Понедельник",
        "Вторник",
        "Среда",
        "Четверг",
        "Пятница",
        "Суббота",
        "Воскресенье"
    ]

    total = 0

    for day in weekdays:
        count = 0

        for lesson in schedule:
            lesson_day = lesson.get("day", "").strip().lower()

            if lesson_day == day.lower():
                count += 1

        print(f"{day}: {count} занятий")

        total += count

    print("-" * 30)
    print(f"Всего занятий за неделю: {total}")

def show_today_schedule():
    from datetime import date

    if not schedule:
        show_warning("Расписание пока пустое.")
        return

    weekdays = [
        "Понедельник",
        "Вторник",
        "Среда",
        "Четверг",
        "Пятница",
        "Суббота",
        "Воскресенье"
    ]

    today = weekdays[date.today().weekday()]

    today_lessons = [
        lesson for lesson in schedule
        if lesson.get("day", "").strip().lower() == today.lower()
    ]

    show_title(f"РАСПИСАНИЕ НА СЕГОДНЯ: {today.upper()}")

    if not today_lessons:
        show_warning("На сегодня занятий нет.")
        return

    today_lessons.sort(key=lambda lesson: lesson["time"])

    for number, lesson in enumerate(today_lessons, start=1):
        print(
            f"{number}. {lesson['time']} — "
            f"{lesson['subject']}"
        )

    print("-" * 30)
    print(f"Всего занятий сегодня: {len(today_lessons)}")

def show_free_time():
    if not schedule:
        show_warning("Расписание пока пустое.")
        return

    weekdays = [
        "Понедельник",
        "Вторник",
        "Среда",
        "Четверг",
        "Пятница",
        "Суббота",
        "Воскресенье"
    ]

    day = input(
        "Введите день недели: "
    ).strip().capitalize()

    if day not in weekdays:
        show_error("Такого дня недели нет.")
        return

    lessons = [
        lesson for lesson in schedule
        if lesson.get("day", "").strip().lower() == day.lower()
    ]

    if len(lessons) < 2:
        show_warning(
            "Для расчёта свободного времени нужно минимум 2 занятия."
        )
        return

    lessons.sort(key=lambda lesson: lesson["time"])

    show_title(f"СВОБОДНОЕ ВРЕМЯ: {day.upper()}")

    for i in range(len(lessons) - 1):
        first_time = datetime.strptime(
            lessons[i]["time"], "%H:%M"
        )

        second_time = datetime.strptime(
            lessons[i + 1]["time"], "%H:%M"
        )

        difference = second_time - first_time

        minutes = difference.total_seconds() // 60

        print(
            f"После {lessons[i]['subject']} "
            f"до {lessons[i + 1]['subject']}: "
            f"{int(minutes)} минут"
        )

def show_next_lesson():
    if not schedule:
        show_warning("Расписание пока пустое.")
        return

    weekdays = [
        "Понедельник",
        "Вторник",
        "Среда",
        "Четверг",
        "Пятница",
        "Суббота",
        "Воскресенье"
    ]

    day = input(
        "Введите день недели: "
    ).strip().capitalize()

    if day not in weekdays:
        show_error("Такого дня недели нет.")
        return

    lessons = [
        lesson for lesson in schedule
        if lesson.get("day", "").strip().lower() == day.lower()
    ]

    if not lessons:
        show_warning("На этот день занятий нет.")
        return

    lessons.sort(key=lambda lesson: lesson["time"])

    next_lesson = lessons[0]

    show_title("БЛИЖАЙШЕЕ ЗАНЯТИЕ")

    print(f"День: {next_lesson['day']}")
    print(f"Время: {next_lesson['time']}")
    print(f"Предмет: {next_lesson['subject']}")

def search_lessons_by_time():
    if not schedule:
        show_warning("Расписание пока пустое.")
        return

    show_title("ПОИСК ЗАНЯТИЙ ПО ВРЕМЕНИ")

    search_time = input(
        "Введите время занятия (например, 10:00): "
    ).strip()

    try:
        datetime.strptime(search_time, "%H:%M")
    except ValueError:
        show_error("Неверное время. Используйте формат ЧЧ:ММ.")
        return

    found_lessons = [
        lesson for lesson in schedule
        if lesson.get("time", "").strip() == search_time
    ]

    if not found_lessons:
        show_warning("Занятий на это время нет.")
        return

    show_title("НАЙДЕННЫЕ ЗАНЯТИЯ")

    for number, lesson in enumerate(found_lessons, start=1):
        print(
            f"{number}. {lesson['day']} — "
            f"{lesson['time']} — {lesson['subject']}"
        )

    print("-" * 30)
    print(f"Всего найдено занятий: {len(found_lessons)}")

def change_lesson_day():
    if not schedule:
        show_warning("Расписание пока пустое.")
        return

    show_title("ИЗМЕНЕНИЕ ДНЯ ЗАНЯТИЯ")

    for number, lesson in enumerate(schedule, start=1):
        print(
            f"{number}. {lesson['day']} — "
            f"{lesson['time']} — {lesson['subject']}"
        )

    try:
        number = int(input("\nВведите номер занятия: "))

        if number < 1 or number > len(schedule):
            show_error("Такого номера нет.")
            return

    except ValueError:
        show_error("Введите номер цифрами.")
        return

    lesson = schedule[number - 1]

    valid_days = [
        "Понедельник",
        "Вторник",
        "Среда",
        "Четверг",
        "Пятница",
        "Суббота",
        "Воскресенье"
    ]

    new_day = input(
        "Введите новый день недели: "
    ).strip().capitalize()

    if new_day not in valid_days:
        show_error("Такого дня недели нет.")
        return

    for other_lesson in schedule:
        if (
            other_lesson is not lesson
            and other_lesson["day"] == new_day
            and other_lesson["time"] == lesson["time"]
        ):
            show_error(
                "На этот день и время занятие уже добавлено."
            )
            return

    lesson["day"] = new_day

    save_schedule()

    show_success("День занятия успешно изменён!")

def count_lessons_by_subject():
    if not schedule:
        show_warning("Расписание пока пустое.")
        return

    show_title("СТАТИСТИКА ПО ПРЕДМЕТАМ")

    subjects = {}

    for lesson in schedule:
        subject = lesson.get("subject", "").strip()

        if subject:
            if subject not in subjects:
                subjects[subject] = 0

            subjects[subject] += 1

    if not subjects:
        show_warning("Предметы не найдены.")
        return

    for subject, count in sorted(subjects.items()):
        print(f"{subject}: {count} занятий")

    print("-" * 30)

    total = sum(subjects.values())

    print(f"Всего занятий: {total}")
    print(f"Всего предметов: {len(subjects)}")

def export_schedule():
    if not schedule:
        show_warning("Расписание пока пустое.")
        return

    weekdays = [
        "Понедельник",
        "Вторник",
        "Среда",
        "Четверг",
        "Пятница",
        "Суббота",
        "Воскресенье"
    ]

    lines = []
    lines.append("МОЁ УЧЕБНОЕ РАСПИСАНИЕ")
    lines.append("=" * 35)

    for day in weekdays:
        lessons = [
            lesson for lesson in schedule
            if lesson.get("day", "").strip().lower() == day.lower()
        ]

        if lessons:
            lessons.sort(key=lambda lesson: lesson["time"])

            lines.append("")
            lines.append(day.upper())

            for lesson in lessons:
                lines.append(
                    f"{lesson['time']} — {lesson['subject']}"
                )

    file_path = Path(__file__).resolve().parent / "my_schedule.txt"

    with open(file_path, "w", encoding="utf-8") as file:
        file.write("\n".join(lines))

    show_success("Расписание успешно сохранено!")
    print(f"Файл находится здесь: {file_path}")

def import_schedule():
    file_path = Path(__file__).resolve().parent / "import_schedule.txt"

    if not file_path.exists():
        show_warning("Файл import_schedule.txt не найден.")
        return

    weekdays = [
        "Понедельник",
        "Вторник",
        "Среда",
        "Четверг",
        "Пятница",
        "Суббота",
        "Воскресенье"
    ]

    imported_count = 0

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            lines = file.readlines()

        for line in lines:
            line = line.strip()

            if not line or "—" not in line:
                continue

            try:
                day, lesson_info = line.split(";", 1)
                time, subject = lesson_info.split("—", 1)

                day = day.strip().capitalize()
                time = time.strip()
                subject = subject.strip()

                if day not in weekdays or not subject:
                    continue

                datetime.strptime(time, "%H:%M")

                duplicate = False

                for lesson in schedule:
                    if (
                        lesson["day"] == day
                        and lesson["time"] == time
                    ):
                        duplicate = True
                        break

                if duplicate:
                    continue

                schedule.append({
                    "day": day,
                    "time": time,
                    "subject": subject
                })

                imported_count += 1

            except ValueError:
                continue

        save_schedule()
        show_success(
            f"Импортировано занятий: {imported_count}"
        )

    except OSError:
        show_error("Не удалось прочитать файл.")

def show_schedule_table():
    if not schedule:
        show_warning("Расписание пока пустое.")
        return

    weekdays = [
        "Понедельник",
        "Вторник",
        "Среда",
        "Четверг",
        "Пятница",
        "Суббота",
        "Воскресенье"
    ]

    show_title("РАСПИСАНИЕ В ВИДЕ ТАБЛИЦЫ")

    print("-" * 60)
    print(f"{'ДЕНЬ':<18} {'ВРЕМЯ':<12} {'ПРЕДМЕТ'}")
    print("-" * 60)

    for day in weekdays:
        lessons = [
            lesson for lesson in schedule
            if lesson.get("day", "").strip().lower() == day.lower()
        ]

        lessons.sort(key=lambda lesson: lesson["time"])

        for lesson in lessons:
            print(
                f"{day:<18} "
                f"{lesson['time']:<12} "
                f"{lesson['subject']}"
            )

    print("-" * 60)
    print(f"Всего занятий: {len(schedule)}")

def check_schedule_conflicts():
    if not schedule:
        show_warning("Расписание пока пустое.")
        return

    show_title("ПРОВЕРКА РАСПИСАНИЯ")

    conflicts = []

    for i in range(len(schedule)):
        for j in range(i + 1, len(schedule)):
            first = schedule[i]
            second = schedule[j]

            if (
                first["day"] == second["day"]
                and first["time"] == second["time"]
            ):
                conflicts.append((first, second))

    if not conflicts:
        show_success("Конфликтов в расписании не найдено!")
        return

    show_warning(
        f"Найдено конфликтов: {len(conflicts)}"
    )

    for number, conflict in enumerate(conflicts, start=1):
        first, second = conflict

        print(f"\nКонфликт №{number}")
        print(f"День: {first['day']}")
        print(f"Время: {first['time']}")
        print(f"Занятие 1: {first['subject']}")
        print(f"Занятие 2: {second['subject']}")


def backup_schedule():
    if not DATA_FILE.exists():
        show_warning("Файл расписания пока не создан.")
        return

    backup_folder = Path(__file__).resolve().parent / "backups"

    backup_folder.mkdir(exist_ok=True)

    backup_file = backup_folder / "schedule_backup.json"

    try:
        shutil.copy2(DATA_FILE, backup_file)

        show_success("Резервная копия расписания создана!")

        print(f"Файл сохранён здесь: {backup_file}")

    except OSError:
        show_error("Не удалось создать резервную копию.")


def restore_schedule_backup():
    global schedule

    backup_folder = Path(__file__).resolve().parent / "backups"
    backup_file = backup_folder / "schedule_backup.json"

    if not backup_file.exists():
        show_warning("Резервная копия не найдена.")
        return

    confirm = input(
        "\nВосстановить расписание из копии? "
        "Текущие данные будут заменены. (да/нет): "
    ).strip().lower()

    if confirm != "да":
        show_warning("Восстановление отменено.")
        return

    try:
        with open(backup_file, "r", encoding="utf-8") as file:
            backup_data = json.load(file)

        if not isinstance(backup_data, list):
            show_error("Файл резервной копии имеет неверный формат.")
            return

        schedule = backup_data
        save_schedule()

        show_success("Расписание успешно восстановлено!")

    except (OSError, json.JSONDecodeError):
        show_error("Не удалось восстановить расписание.")


def show_schedule_backups():
    backup_folder = Path(__file__).resolve().parent / "backups"

    if not backup_folder.exists():
        show_warning("Папка с резервными копиями не найдена.")
        return

    backup_files = list(backup_folder.glob("*.json"))

    if not backup_files:
        show_warning("Резервных копий пока нет.")
        return

    show_title("РЕЗЕРВНЫЕ КОПИИ")

    for number, backup_file in enumerate(backup_files, start=1):
        file_size = backup_file.stat().st_size

        print(f"{number}. {backup_file.name}")
        print(f"   Размер файла: {file_size} байт")
        print()


def delete_schedule_backup():
    backup_folder = Path(__file__).resolve().parent / "backups"

    if not backup_folder.exists():
        show_warning("Папка с резервными копиями не найдена.")
        return

    backup_files = list(backup_folder.glob("*.json"))

    if not backup_files:
        show_warning("Резервных копий пока нет.")
        return

    show_title("УДАЛЕНИЕ РЕЗЕРВНОЙ КОПИИ")

    for number, backup_file in enumerate(backup_files, start=1):
        print(f"{number}. {backup_file.name}")

    try:
        choice = int(input("\nВведите номер копии для удаления: "))

        if choice < 1 or choice > len(backup_files):
            show_error("Неверный номер.")
            return

        selected_file = backup_files[choice - 1]

        confirm = input(
            f"Удалить файл {selected_file.name}? (да/нет): "
        ).strip().lower()

        if confirm != "да":
            show_warning("Удаление отменено.")
            return

        selected_file.unlink()

        show_success("Резервная копия удалена!")

    except ValueError:
        show_error("Введите число.")

    except OSError:
        show_error("Не удалось удалить файл.")


def check_schedule_file():
    if not DATA_FILE.exists():
        show_warning("Файл расписания пока не создан.")
        return

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            show_error("Ошибка: данные расписания должны быть списком.")
            return

        for lesson in data:
            if not isinstance(lesson, dict):
                show_error("Ошибка: найдена неправильная запись занятия.")
                return

        show_success("Файл расписания исправен!")
        print(f"Количество занятий: {len(data)}")

    except json.JSONDecodeError:
        show_error("Файл расписания повреждён: ошибка JSON.")

    except OSError:
        show_error("Не удалось открыть файл расписания.")


def validate_schedule():
    if not DATA_FILE.exists():
        show_warning("Файл расписания пока не создан.")
        return

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            show_error("Расписание должно быть списком.")
            return

        errors = []

        for number, lesson in enumerate(data, start=1):
            if not isinstance(lesson, dict):
                errors.append(f"Запись №{number} не является словарём.")
                continue

            if not lesson.get("day"):
                errors.append(f"Занятие №{number}: отсутствует день.")

            if not lesson.get("time"):
                errors.append(f"Занятие №{number}: отсутствует время.")

            if not lesson.get("subject"):
                errors.append(f"Занятие №{number}: отсутствует предмет.")

            time = lesson.get("time")

            if time:
                try:
                    datetime.strptime(time, "%H:%M")
                except ValueError:
                    errors.append(
                        f"Занятие №{number}: неправильный формат времени."
                    )

        show_title("РЕЗУЛЬТАТ ПРОВЕРКИ")

        if errors:
            for error in errors:
                show_error(error)

            print(f"\nВсего найдено ошибок: {len(errors)}")
        else:
            show_success("Все занятия заполнены правильно!")
            print(f"Проверено занятий: {len(data)}")

    except json.JSONDecodeError:
        show_error("Файл расписания повреждён.")
    except OSError:
        show_error("Не удалось прочитать файл.")


def check_schedule_days():
    if not DATA_FILE.exists():
        show_warning("Файл расписания пока не создан.")
        return

    allowed_days = [
        "понедельник",
        "вторник",
        "среда",
        "четверг",
        "пятница",
        "суббота",
        "воскресенье"
    ]

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            show_error("Расписание должно быть списком.")
            return

        errors = []

        for number, lesson in enumerate(data, start=1):
            if not isinstance(lesson, dict):
                continue

            day = lesson.get("day")

            if not isinstance(day, str) or not day.strip():
                errors.append(f"Занятие №{number}: день не указан.")
                continue

            if day.strip().casefold() not in allowed_days:
                errors.append(
                    f"Занятие №{number}: неизвестный день «{day}»."
                )

        show_title("ПРОВЕРКА ДНЕЙ НЕДЕЛИ")

        if errors:
            for error in errors:
                show_error(error)

            print(f"\nНайдено ошибок: {len(errors)}")
        else:
            show_success("Все дни недели указаны правильно!")
            print(f"Проверено занятий: {len(data)}")

    except json.JSONDecodeError:
        show_error("Файл расписания повреждён.")
    except OSError:
        show_error("Не удалось прочитать файл.")


def check_schedule_times():
    if not DATA_FILE.exists():
        show_warning("Файл расписания пока не создан.")
        return

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            show_error("Расписание должно быть списком.")
            return

        errors = []

        for number, lesson in enumerate(data, start=1):
            if not isinstance(lesson, dict):
                continue

            time = lesson.get("time")

            if not isinstance(time, str) or not time.strip():
                errors.append(f"Занятие №{number}: время не указано.")
                continue

            try:
                datetime.strptime(time, "%H:%M")
            except ValueError:
                errors.append(
                    f"Занятие №{number}: неправильное время «{time}»."
                )

        show_title("ПРОВЕРКА ВРЕМЕНИ")

        if errors:
            for error in errors:
                show_error(error)

            print(f"\nНайдено ошибок: {len(errors)}")
        else:
            show_success("Время всех занятий указано правильно!")
            print(f"Проверено занятий: {len(data)}")

    except json.JSONDecodeError:
        show_error("Файл расписания повреждён.")
    except OSError:
        show_error("Не удалось прочитать файл.")


def check_schedule_subjects():
    if not DATA_FILE.exists():
        show_warning("Файл расписания пока не создан.")
        return

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            show_error("Расписание должно быть списком.")
            return

        errors = []

        for number, lesson in enumerate(data, start=1):
            if not isinstance(lesson, dict):
                continue

            subject = lesson.get("subject")

            if not isinstance(subject, str):
                errors.append(
                    f"Занятие №{number}: название предмета должно быть текстом."
                )
                continue

            if not subject.strip():
                errors.append(
                    f"Занятие №{number}: название предмета не указано."
                )
            elif subject != subject.strip():
                errors.append(
                    f"Занятие №{number}: уберите лишние пробелы "
                    "в названии предмета."
                )

        show_title("ПРОВЕРКА НАЗВАНИЙ ПРЕДМЕТОВ")

        if errors:
            for error in errors:
                show_error(error)

            print(f"\nНайдено ошибок: {len(errors)}")
        else:
            show_success("Названия предметов заполнены правильно!")
            print(f"Проверено занятий: {len(data)}")

    except json.JSONDecodeError:
        show_error("Файл расписания повреждён.")
    except OSError:
        show_error("Не удалось прочитать файл.")       


def sort_schedule():
    if not schedule:
        show_warning("Расписание пока пустое.")
        return

    days_order = {
        "понедельник": 1,
        "вторник": 2,
        "среда": 3,
        "четверг": 4,
        "пятница": 5,
        "суббота": 6,
        "воскресенье": 7
    }

    def get_sort_key(lesson):
        if not isinstance(lesson, dict):
            return (8, datetime.max)

        day = lesson.get("day", "")
        time = lesson.get("time", "")

        if isinstance(day, str):
            day_number = days_order.get(day.strip().lower(), 8)
        else:
            day_number = 8

        try:
            time_value = datetime.strptime(time, "%H:%M")
        except (ValueError, TypeError):
            time_value = datetime.max

        return (day_number, time_value)

    schedule.sort(key=get_sort_key)

    save_schedule()

    show_success("Расписание успешно отсортировано!")
    show_schedule()


def show_schedule_summary():
    if not schedule:
        show_warning("Расписание пока пустое.")
        return

    subjects = set()
    days = set()
    times = []

    for lesson in schedule:
        if not isinstance(lesson, dict):
            continue

        subject = lesson.get("subject")
        day = lesson.get("day")
        time = lesson.get("time")

        if isinstance(subject, str) and subject.strip():
            subjects.add(subject.strip().casefold())

        if isinstance(day, str) and day.strip():
            days.add(day.strip().casefold())

        if isinstance(time, str):
            try:
                times.append(datetime.strptime(time, "%H:%M"))
            except ValueError:
                pass

    show_title("СТАТИСТИКА РАСПИСАНИЯ")

    print(f"Всего занятий: {len(schedule)}")
    print(f"Разных предметов: {len(subjects)}")
    print(f"Учебных дней: {len(days)}")

    if times:
        earliest = min(times).strftime("%H:%M")
        latest = max(times).strftime("%H:%M")

        print(f"Самое раннее начало: {earliest}")
        print(f"Самое позднее начало: {latest}")


def show_schedule_workload():
    if not schedule:
        show_warning("Расписание пока пустое.")
        return

    days_order = [
        "Понедельник",
        "Вторник",
        "Среда",
        "Четверг",
        "Пятница",
        "Суббота",
        "Воскресенье"
    ]

    counts = {day: 0 for day in days_order}

    for lesson in schedule:
        if not isinstance(lesson, dict):
            continue

        day = lesson.get("day")

        if isinstance(day, str):
            for day_name in days_order:
                if day.strip().casefold() == day_name.casefold():
                    counts[day_name] += 1
                    break

    show_title("ЗАГРУЖЕННОСТЬ ПО ДНЯМ")

    for day, count in counts.items():
        bar = "■" * count
        print(f"{day:15} | {bar} ({count})")

    max_count = max(counts.values())

    if max_count == 0:
        show_warning("Не удалось найти занятия с правильными днями.")
        return

    busiest_days = [
        day for day, count in counts.items()
        if count == max_count
    ]

    print()
    print("Самый загруженный день:", ", ".join(busiest_days))
    print("Количество занятий:", max_count)


def show_free_days():
    if not schedule:
        show_warning("Расписание пока пустое.")
        return

    days_order = [
        "Понедельник",
        "Вторник",
        "Среда",
        "Четверг",
        "Пятница",
        "Суббота",
        "Воскресенье"
    ]

    busy_days = set()

    for lesson in schedule:
        if not isinstance(lesson, dict):
            continue

        day = lesson.get("day")

        if isinstance(day, str):
            for day_name in days_order:
                if day.strip().casefold() == day_name.casefold():
                    busy_days.add(day_name)
                    break

    if not busy_days:
        show_warning("Не удалось определить учебные дни.")
        return

    free_days = [
        day for day in days_order
        if day not in busy_days
    ]

    show_title("СВОБОДНЫЕ ДНИ")

    if free_days:
        print("У тебя нет занятий в следующие дни:\n")

        for day in free_days:
            print(f"✅ {day}")

        print(f"\nВсего свободных дней: {len(free_days)}")
    else:
        show_success("Свободных дней на неделе нет.")


def export_schedule_report():
    if not schedule:
        show_warning("Расписание пока пустое.")
        return

    days_order = [
        "Понедельник",
        "Вторник",
        "Среда",
        "Четверг",
        "Пятница",
        "Суббота",
        "Воскресенье"
    ]

    counts = {day: 0 for day in days_order}
    subjects = set()

    for lesson in schedule:
        if not isinstance(lesson, dict):
            continue

        day = lesson.get("day")
        subject = lesson.get("subject")

        if not isinstance(day, str):
            continue

        for day_name in days_order:
            if day.strip().casefold() == day_name.casefold():
                counts[day_name] += 1

                if isinstance(subject, str) and subject.strip():
                    subjects.add(subject.strip().casefold())

                break

    total_lessons = sum(counts.values())
    busy_days = sum(1 for count in counts.values() if count > 0)

    average = total_lessons / busy_days if busy_days > 0 else 0

    report = [
        "ОТЧЁТ ПО УЧЕБНОМУ РАСПИСАНИЮ",
        "=" * 35,
        f"Всего занятий: {total_lessons}",
        f"Количество предметов: {len(subjects)}",
        f"Учебных дней: {busy_days}",
        f"Среднее количество занятий за день: {average:.1f}",
        "",
        "ЗАГРУЖЕННОСТЬ ПО ДНЯМ:"
    ]

    for day, count in counts.items():
        report.append(f"{day}: {count} занятий")

    report_file = Path(__file__).resolve().parent / "schedule_report.txt"

    try:
        with open(report_file, "w", encoding="utf-8") as file:
            file.write("\n".join(report))

        show_success("Отчёт успешно сохранён!")
        print(f"Путь к файлу: {report_file}")

    except OSError:
        show_error("Не удалось сохранить отчёт.")


def export_schedule_csv():
    if not schedule:
        show_warning("Расписание пока пустое.")
        return

    export_file = (
        Path(__file__).resolve().parent / "schedule_export.csv"
    )

    try:
        with open(
            export_file,
            "w",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            writer = csv.writer(file, delimiter=";")

            writer.writerow([
                "День недели",
                "Время",
                "Предмет"
            ])

            for lesson in schedule:
                if isinstance(lesson, dict):
                    writer.writerow([
                        lesson.get("day", ""),
                        lesson.get("time", ""),
                        lesson.get("subject", "")
                    ])

        show_success("Расписание успешно экспортировано в CSV!")
        print(f"Файл сохранён: {export_file}")

    except OSError:
        show_error("Не удалось создать CSV-файл.")


def import_schedule_csv():
    import_file = (
        Path(__file__).resolve().parent / "schedule_export.csv"
    )

    if not import_file.exists():
        show_warning("CSV-файл не найден.")
        return

    added = 0
    skipped = 0

    try:
        with open(
            import_file,
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            reader = csv.DictReader(file, delimiter=";")

            required_columns = [
                "День недели",
                "Время",
                "Предмет"
            ]

            if reader.fieldnames != required_columns:
                show_error("Неправильный формат CSV-файла.")
                return

            for row in reader:
                day = (row.get("День недели") or "").strip()
                time = (row.get("Время") or "").strip()
                subject = (row.get("Предмет") or "").strip()

                if not day or not time or not subject:
                    skipped += 1
                    continue

                try:
                    datetime.strptime(time, "%H:%M")
                except ValueError:
                    skipped += 1
                    continue

                duplicate = any(
                    isinstance(lesson, dict)
                    and str(lesson.get("day", "")).strip().casefold()
                    == day.casefold()
                    and str(lesson.get("time", "")).strip() == time
                    for lesson in schedule
                )

                if duplicate:
                    skipped += 1
                    continue

                schedule.append({
                    "day": day,
                    "time": time,
                    "subject": subject
                })

                added += 1

        if added > 0:
            save_schedule()

        show_title("РЕЗУЛЬТАТ ИМПОРТА")
        show_success(f"Добавлено занятий: {added}")
        print(f"Пропущено записей: {skipped}")

    except (OSError, csv.Error, UnicodeDecodeError):
        show_error("Не удалось прочитать CSV-файл.")


def create_dated_backup():
    if not DATA_FILE.exists():
        show_warning("Файл расписания пока не создан.")
        return

    backup_folder = Path(__file__).resolve().parent / "backups"

    try:
        backup_folder.mkdir(exist_ok=True)

        current_time = datetime.now().strftime("%Y-%m-%d_%H-%M-%S-%f")

        backup_file = backup_folder / f"schedule_backup_{current_time}.json"

        shutil.copy2(DATA_FILE, backup_file)

        show_success("Новая резервная копия создана!")
        print(f"Файл сохранён: {backup_file}")

    except OSError:
        show_error("Не удалось создать резервную копию.")


def restore_dated_backup():
    global schedule

    backup_folder = Path(__file__).resolve().parent / "backups"

    if not backup_folder.exists():
        show_warning("Папка с резервными копиями не найдена.")
        return

    backup_files = sorted(
        backup_folder.glob("schedule_backup_*.json"),
        reverse=True
    )

    if not backup_files:
        show_warning("Резервных копий с датой пока нет.")
        return

    show_title("ВЫБОР РЕЗЕРВНОЙ КОПИИ")

    for number, backup_file in enumerate(backup_files, start=1):
        print(f"{number}. {backup_file.name}")

    try:
        choice = int(input("\nВведите номер копии: "))

        if choice < 1 or choice > len(backup_files):
            show_error("Неверный номер копии.")
            return

        selected_file = backup_files[choice - 1]

        confirm = input(
            "\nВосстановить эту копию? "
            "Текущее расписание будет заменено. (да/нет): "
        ).strip().lower()

        if confirm != "да":
            show_warning("Восстановление отменено.")
            return

        with open(selected_file, "r", encoding="utf-8") as file:
            backup_data = json.load(file)

        if not isinstance(backup_data, list):
            show_error("Резервная копия имеет неправильный формат.")
            return

        for lesson in backup_data:
            if not isinstance(lesson, dict):
                show_error("В резервной копии обнаружена ошибка.")
                return

        schedule = backup_data
        save_schedule()

        show_success("Расписание восстановлено!")
        print(f"Использована копия: {selected_file.name}")

    except ValueError:
        show_error("Введите номер копии.")

    except (OSError, json.JSONDecodeError):
        show_error("Не удалось восстановить резервную копию.")


def remove_duplicate_lessons():
    if not schedule:
        show_warning("Расписание пока пустое.")
        return

    seen = set()
    unique_schedule = []
    removed = 0

    for lesson in schedule:
        if not isinstance(lesson, dict):
            unique_schedule.append(lesson)
            continue

        day = lesson.get("day")
        time = lesson.get("time")
        subject = lesson.get("subject")

        if not all(
            isinstance(value, str) and value.strip()
            for value in (day, time, subject)
        ):
            unique_schedule.append(lesson)
            continue

        key = (
            day.strip().casefold(),
            time.strip(),
            subject.strip().casefold()
        )

        if key in seen:
            removed += 1
        else:
            seen.add(key)
            unique_schedule.append(lesson)

    if removed == 0:
        show_success("Повторяющихся занятий не найдено!")
        return

    schedule[:] = unique_schedule
    save_schedule()

    show_success("Повторяющиеся занятия удалены!")
    print(f"Удалено дубликатов: {removed}")
    print(f"Осталось занятий: {len(schedule)}")


def check_full_schedule():
    show_title("ПОЛНАЯ ПРОВЕРКА РАСПИСАНИЯ")

    print("\n1. Проверка файла:")
    check_schedule_file()

    print("\n2. Проверка заполнения занятий:")
    validate_schedule()

    print("\n3. Проверка дней недели:")
    check_schedule_days()

    print("\n4. Проверка времени:")
    check_schedule_times()

    print("\n5. Проверка названий предметов:")
    check_schedule_subjects()

    show_success("Полная проверка расписания завершена!")

def change_lesson_time():
    if not schedule:
        show_warning("Расписание пока пустое.")
        return

    show_title("ИЗМЕНЕНИЕ ВРЕМЕНИ ЗАНЯТИЯ")

    for number, lesson in enumerate(schedule, start=1):
        print(
            f"{number}. {lesson['day']} — "
            f"{lesson['time']} — {lesson['subject']}"
        )

    try:
        number = int(input("\nВведите номер занятия: "))

        if number < 1 or number > len(schedule):
            show_error("Такого номера нет.")
            return

    except ValueError:
        show_error("Введите номер цифрами.")
        return

    lesson = schedule[number - 1]

    new_time = input(
        "Введите новое время (например, 09:30): "
    ).strip()

    try:
        datetime.strptime(new_time, "%H:%M")
    except ValueError:
        show_error("Неверное время. Используйте формат ЧЧ:ММ.")
        return

    for other_lesson in schedule:
        if (
            other_lesson is not lesson
            and other_lesson["day"] == lesson["day"]
            and other_lesson["time"] == new_time
        ):
            show_error(
                "На этот день и время занятие уже добавлено."
            )
            return

    lesson["time"] = new_time

    save_schedule()
    show_success("Время занятия изменено!")

def change_lesson_time():
    if not schedule:
        show_warning("Расписание пока пустое.")
        return

    show_title("ИЗМЕНЕНИЕ ВРЕМЕНИ ЗАНЯТИЯ")

    for number, lesson in enumerate(schedule, start=1):
        print(
            f"{number}. {lesson['day']} — "
            f"{lesson['time']} — {lesson['subject']}"
        )

    try:
        number = int(input("\nВведите номер занятия: "))

        if number < 1 or number > len(schedule):
            show_error("Такого номера нет.")
            return

    except ValueError:
        show_error("Введите номер цифрами.")
        return

    lesson = schedule[number - 1]

    new_time = input(
        "Введите новое время (например, 09:30): "
    ).strip()

    try:
        datetime.strptime(new_time, "%H:%M")
    except ValueError:
        show_error("Неверное время. Используйте формат ЧЧ:ММ.")
        return

    for other_lesson in schedule:
        if (
            other_lesson is not lesson
            and other_lesson["day"] == lesson["day"]
            and other_lesson["time"] == new_time
        ):
            show_error(
                "На этот день и время занятие уже добавлено."
            )
            return

    lesson["time"] = new_time

    save_schedule()
    show_success("Время занятия изменено!")

def change_lesson_subject():
    if not schedule:
        show_warning("Расписание пока пустое.")
        return

    show_title("ИЗМЕНЕНИЕ ПРЕДМЕТА")

    for number, lesson in enumerate(schedule, start=1):
        print(
            f"{number}. {lesson['day']} — "
            f"{lesson['time']} — {lesson['subject']}"
        )

    try:
        number = int(input("\nВведите номер занятия: "))

        if number < 1 or number > len(schedule):
            show_error("Такого номера нет.")
            return

    except ValueError:
        show_error("Введите номер цифрами.")
        return

    new_subject = input(
        "Введите новое название предмета: "
    ).strip()

    if not new_subject:
        show_error("Название предмета не может быть пустым.")
        return

    schedule[number - 1]["subject"] = new_subject

    save_schedule()
    show_success("Название предмета успешно изменено!")


def schedule_menu():
    while True:
        show_title("МОЁ РАСПИСАНИЕ")

        print("1. Добавить занятие")
        print("2. Показать расписание")
        print("3. Удалить занятие")
        print("4. Расписание по дням недели")
        print("5. Изменить время занятия")
        print("6. Изменить название предмета")
        print("7. Очистить расписание за день")
        print("8. Найти занятие по предмету")
        print("9. Количество занятий по дням недели")
        print("10. Расписание на сегодня")
        print("11. Свободное время между занятиями")
        print("12. Ближайшее занятие")
        print("13. Найти занятия по времени")
        print("14. Изменить день занятия")
        print("15. Статистика по предметам")
        print("16. Сохранить расписание в TXT")
        print("17. Импортировать расписание из TXT")
        print("18. Показать расписание таблицей")
        print("19. Проверить расписание на конфликты")
        print("20. Создать резервную копию расписания")
        print("21. Восстановить расписание из копии")
        print("22. Посмотреть резервные копии")
        print("23. Удалить резервную копию")
        print("24. Проверить файл расписания")
        print("25. Проверить правильность занятий")
        print("26. Проверить дни недели")
        print("27. Проверить время занятий")
        print("28. Полная проверка расписания")
        print("29. Проверить названия предметов")
        print("30. Отсортировать расписание")
        print("31. Статистика расписания")
        print("32. Загруженность по дням недели")
        print("33. Показать свободные дни")
        print("34. Сохранить отчёт по расписанию в TXT")
        print("35. Экспортировать расписание в CSV")
        print("36. Импортировать расписание из CSV")
        print("37. Создать резервную копию с датой")
        print("38. Восстановить выбранную резервную копию")
        print("39. Удалить повторяющиеся занятия")
        print("0. Назад")

        choice = input("\nВыберите пункт: ")

        if choice == "1":
            add_lesson()
        elif choice == "2":
            show_schedule()
        elif choice == "3":
            delete_lesson()
        elif choice == "4":
            show_schedule_by_day()
        elif choice == "5":
            change_lesson_time()
        elif choice == "6":
            change_lesson_subject()
        elif choice == "7":
            delete_day_schedule()
        elif choice == "8":
            search_lessons()
        elif choice == "9":
            count_lessons_by_day()
        elif choice == "10":
            show_today_schedule()
        elif choice == "11":
            show_free_time()
        elif choice == "12":
            show_next_lesson()
        elif choice == "13":
            search_lessons_by_time()
        elif choice == "14":
            change_lesson_day()
        elif choice == "15":
            count_lessons_by_subject()
        elif choice == "16":
            export_schedule()
        elif choice == "17":
            import_schedule()
        elif choice == "18":
                show_schedule_table()   
        elif choice == "19":
            check_schedule_conflicts()
        elif choice == "20":
            backup_schedule()
        elif choice == "21":
            restore_schedule_backup()
        elif choice == "22":
            show_schedule_backups()
        elif choice == "23":
            delete_schedule_backup()
        elif choice == "24":
            check_schedule_file()
        elif choice == "25":
            validate_schedule()
        elif choice == "26":
            check_schedule_days()
        elif choice == "27":
            check_schedule_times()
        elif choice == "28":
            check_full_schedule()
        elif choice == "29":
            check_schedule_subjects()
        elif choice == "30":
            sort_schedule()
        elif choice == "31":
            show_schedule_summary()
        elif choice == "32":
            show_schedule_workload()
        elif choice == "33":
            show_free_days()
        elif choice == "34":
            export_schedule_report()
        elif choice == "35":
            export_schedule_csv()
        elif choice == "36":
            import_schedule_csv()
        elif choice == "37":
            create_dated_backup()
        elif choice == "38":
            restore_dated_backup()
        elif choice == "39":
            remove_duplicate_lessons()
        elif choice == "0":
            break
        else:
            show_error("Такого пункта нет.")
