"""Публикация последнего созданного поста в Telegram"""
import os
import json
import sys
from pathlib import Path
from dotenv import load_dotenv

# Добавляем путь к модулю
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from vietbot.tools import TelegramPublisher

def main():
    load_dotenv()
    
    # Находим последний файл
    output_dir = Path(__file__).parent / 'output'
    files = sorted(output_dir.glob('post_*.txt'), key=lambda x: x.stat().st_mtime, reverse=True)
    
    if not files:
        print("❌ Не найдены посты для публикации")
        return
    
    last_file = files[0]
    print(f"📄 Публикую пост из: {last_file.name}")
    
    # Читаем файл
    content = last_file.read_text(encoding='utf-8')
    
    # Извлекаем JSON из markdown блока
    if '```json' in content:
        json_start = content.find('{')
        json_end = content.rfind('}') + 1
        post_data = json.loads(content[json_start:json_end])
    else:
        print("❌ Не удалось найти JSON в файле")
        return
    
    # Получаем текст поста
    final_text = post_data.get('final_post_text', '')
    
    if not final_text:
        print("❌ Текст поста не найден")
        return
    
    print("\n📝 Текст поста:")
    print("-" * 60)
    print(final_text)
    print("-" * 60)
    
    # Публикуем
    publisher = TelegramPublisher()
    
    print("\n📤 Публикация в Telegram...")
    success = publisher.publish_post(None, final_text)
    
    if success:
        print("\n✅ Пост успешно опубликован в канале @vietnam_lowlifer!")
    else:
        print("\n❌ Ошибка публикации. Проверьте:")
        print("  1. TELEGRAM_BOT_TOKEN в .env")
        print("  2. Бот добавлен в канал @vietnam_lowlifer")
        print("  3. Бот имеет права администратора")

if __name__ == "__main__":
    main()
