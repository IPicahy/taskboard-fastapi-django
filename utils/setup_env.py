import os
import re


def clean_str(s):
    # Строго удаляем всё, кроме стандартных английских букв, цифр и символов!
    # Это убьет байт 0xc2 и любые невидимые пробелы Windows.
    return re.sub(r'[^\x20-\x7E]', '', s).strip()


def main():
    print("============================================================")
    print("[НАСТРОЙКА ПОДКЛЮЧЕНИЯ К СУБД]")
    print("Укажите данные для доступа к PostgreSQL.")
    print("ВНИМАНИЕ: Используйте только английскую раскладку!")
    print("============================================================")

    db_user = clean_str(input("Введите логин БД (Enter для 'postgres'): "))
    if not db_user: db_user = "postgres"

    db_pass = clean_str(input("Введите пароль БД: "))

    db_host = clean_str(input("Введите хост (Enter для 'localhost'): "))
    if not db_host: db_host = "localhost"

    db_port = clean_str(input("Введите порт (Enter для '5432'): "))
    if not db_port: db_port = "5432"

    db_name = clean_str(input("Введите имя базы данных (например, taskboard_db): "))
    if not db_name: db_name = "taskboard_db"

    db_url = f"DATABASE_URL=postgresql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}\n"

    env_path = os.path.join(os.getcwd(), ".env")

    # Сохраняем файл в чистом ASCII. Никакие баги кодировок больше не пройдут.
    with open(env_path, "w", encoding="ascii", errors="ignore") as f:
        f.write(db_url)

    print(f"\n[УСПЕХ] Создан идеально чистый файл конфигурации!")


if __name__ == "__main__":
    main()