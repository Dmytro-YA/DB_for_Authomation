"""Работа с базой: подключение и операции CRUD (создать, прочитать, изменить, удалить)."""
import os
import re
from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from dotenv import load_dotenv
from pymongo import MongoClient


def connect():
    """Подключается к MongoDB и возвращает коллекцию people."""
    load_dotenv()  # читает переменные из файла .env
    uri = os.getenv("MONGO_URI")
    if not uri:
        raise RuntimeError("Не найдена переменная MONGO_URI. Создайте файл .env (см. README.md).")

    client = MongoClient(uri, serverSelectionTimeoutMS=10000)
    client.admin.command("ping")  # проверяем, что сервер отвечает
    return client["contacts"]["people"]  # база contacts, коллекция people


def to_id(text):
    """Превращает строку в ObjectId. Если строка неверная, возвращает None."""
    try:
        return ObjectId(text)
    except InvalidId:
        return None


def add_contact(people, name, phone, email=""):
    """CREATE: добавляет документ и возвращает его id."""
    result = people.insert_one({
        "name": name,
        "phone": phone,
        "email": email,
        "created_at": datetime.now(timezone.utc),
    })
    return result.inserted_id


def list_contacts(people):
    """READ: все контакты по алфавиту."""
    return list(people.find().sort("name", 1))


def find_contacts(people, text):
    """READ: поиск по части имени или телефона без учёта регистра."""
    # re.escape нужен, чтобы символы вроде "+" искались буквально
    condition = {"$regex": re.escape(text), "$options": "i"}
    return list(people.find({"$or": [{"name": condition}, {"phone": condition}]}).sort("name", 1))


def update_contact(people, contact_id, changes):
    """UPDATE: меняет только переданные поля. Возвращает True, если контакт найден."""
    oid = to_id(contact_id)
    if oid is None or not changes:
        return False
    return people.update_one({"_id": oid}, {"$set": changes}).matched_count == 1


def delete_contact(people, contact_id):
    """DELETE: удаляет контакт. Возвращает True, если он был удалён."""
    oid = to_id(contact_id)
    if oid is None:
        return False
    return people.delete_one({"_id": oid}).deleted_count == 1
