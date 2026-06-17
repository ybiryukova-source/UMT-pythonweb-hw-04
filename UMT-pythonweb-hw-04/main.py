import argparse
import asyncio
import logging
import sys
from pathlib import Path
from aioshutil import copyfile

# Налаштування логування
logging.basicConfig(
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/errors.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)


async def copy_file(file_path: Path, output_folder: Path):
    try:
        extension = file_path.suffix.lower()

        if extension == "":
            extension = "no_extension"
        else:
            extension = extension[1:]  # прибираємо крапку

        destination_dir = output_folder / extension

        # Безпечно створюємо підпапку
        await asyncio.to_thread(destination_dir.mkdir, parents=True, exist_ok=True)

        destination_file = destination_dir / file_path.name

        # Асинхронне копіювання
        await copyfile(file_path, destination_file)
        print(f"Успішно скопійовано: {file_path.name} -> {extension}/")

    except Exception as error:
        logging.error(f"Помилка копіювання {file_path}: {error}")


async def read_folder(source_folder: Path, output_folder: Path):
    tasks = []
    try:
        if not source_folder.exists():
            return

        # Зчитуємо вміст папки асинхронно
        items = await asyncio.to_thread(list, source_folder.iterdir())

        for item in items:
            is_dir = await asyncio.to_thread(item.is_dir)
            is_file = await asyncio.to_thread(item.is_file)

            if is_dir:
                tasks.append(read_folder(item, output_folder))
            elif is_file:
                tasks.append(copy_file(item, output_folder))

        if tasks:
            await asyncio.gather(*tasks)

    except Exception as error:
        logging.error(f"Помилка читання {source_folder}: {error}")


async def main():
    parser = argparse.ArgumentParser(
        description="Асинхронне сортування файлів за розширенням"
    )
    parser.add_argument("source", help="Вихідна папка")
    parser.add_argument("output", help="Папка призначення")
    args = parser.parse_args()

    # Працюємо через залізобетонний стандартний Path
    source_folder = Path(args.source).resolve()
    output_folder = Path(args.output).resolve()

    if not source_folder.exists():
        print("Помилка: вихідна папка не існує")
        return

    if not source_folder.is_dir():
        print("Помилка: source має бути директорією")
        return

    await asyncio.to_thread(output_folder.mkdir, parents=True, exist_ok=True)
    await read_folder(source_folder, output_folder)
    print("Сортування завершено!")


if __name__ == "__main__":
    asyncio.run(main())