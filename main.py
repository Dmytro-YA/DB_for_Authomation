"""Телефонная книга: меню в консоли."""
from pymongo.errors import PyMongoError

import db

MENU = """
1. Показать все контакты
2. Добавить контакт
3. Найти контакт
4. Изменить контакт
5. Удалить контакт
0. Выход"""


def show(contacts):
    if not contacts:
        print("Ничего не найдено.")
    for c in contacts:
        print(f"{c['_id']} | {c.get('name', '')} | {c.get('phone', '')} | {c.get('email', '')}")


def add(people):
    name = input("Имя: ").strip()
    phone = input("Телефон: ").strip()
    email = input("Email (можно пропустить): ").strip()
    if not name or not phone:
        print("Имя и телефон обязательны.")
        return
    print("Добавлен контакт с id", db.add_contact(people, name, phone, email))


def update(people):
    contact_id = input("Id контакта: ").strip()
    print("Нажмите Enter, чтобы не менять поле.")
    answers = {
        "name": input("Новое имя: ").strip(),
        "phone": input("Новый телефон: ").strip(),
        "email": input("Новый email: ").strip(),
    }
    changes = {field: value for field, value in answers.items() if value}
    if not changes:
        print("Изменений нет.")
    elif db.update_contact(people, contact_id, changes):
        print("Контакт изменён.")
    else:
        print("Контакт с таким id не найден.")


def delete(people):
    contact_id = input("Id контакта: ").strip()
    if input("Точно удалить? (да/нет): ").strip().lower() != "да":
        print("Отменено.")
    elif db.delete_contact(people, contact_id):
        print("Контакт удалён.")
    else:
        print("Контакт с таким id не найден.")


def main():
    try:
        people = db.connect()
    except (RuntimeError, PyMongoError) as error:
        print("Не удалось подключиться:", error)
        return

    print("Подключение установлено.")
    while True:
        print(MENU)
        choice = input("Выберите пункт: ").strip()
        try:
            if choice == "1":
                show(db.list_contacts(people))
            elif choice == "2":
                add(people)
            elif choice == "3":
                show(db.find_contacts(people, input("Имя или телефон: ").strip()))
            elif choice == "4":
                update(people)
            elif choice == "5":
                delete(people)
            elif choice == "0":
                break
            else:
                print("Нет такого пункта.")
        except PyMongoError as error:
            print("Ошибка базы данных:", error)


if __name__ == "__main__":
    main()
