"""Главный файл для запуска VietBot"""
import os
import json
import sys
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# Добавляем путь к модулю
sys.path.insert(0, str(Path(__file__).parent))

from vietbot.crew import VietBotCrew
from vietbot.tools import ImageGenerator, TelegramPublisher


def save_result(result, output_dir="../../output"):
    """Сохранить результат работы в файл"""
    output_path = Path(__file__).parent / output_dir
    output_path.mkdir(exist_ok=True, parents=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = output_path / f"post_{timestamp}.txt"
    
    # Сохраняем как текст вместо JSON
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(str(result))
    
    print(f"\n✓ Результат сохранен: {filename}")
    return filename


def generate_image(image_prompt: str, output_path: str) -> bool:
    """Генерация изображения по промпту"""
    print(f"\n🎨 Генерация изображения...")
    print(f"Промпт: {image_prompt[:100]}...")
    
    generator = ImageGenerator()
    success = generator.generate_from_prompt(
        prompt=image_prompt,
        output_path=output_path
    )
    
    if success:
        print(f"✓ Изображение сохранено: {output_path}")
    else:
        print(f"✗ Ошибка генерации изображения")
    
    return success


def publish_to_telegram(post_data: dict, image_path: str = None) -> bool:
    """Публикация поста в Telegram"""
    print(f"\n📤 Публикация в Telegram...")
    
    publisher = TelegramPublisher()
    
    # Получаем финальный текст поста
    final_text = post_data.get('final_post_text', '')
    
    if not final_text:
        print("✗ Текст поста не найден")
        return False
    
    # Публикация
    success = publisher.publish_post(image_path, final_text)
    
    if success:
        print("✓ Пост опубликован в Telegram")
    else:
        print("✗ Ошибка публикации в Telegram")
    
    return success


def main():
    """Основная функция"""
    print("=" * 60)
    print("🇻🇳 VietBot - Автоматизация постов о Вьетнаме")
    print("=" * 60)
    
    # Загрузка переменных окружения
    load_dotenv()
    
    # Проверка необходимых переменных
    required_vars = ["OPENROUTER_API_KEY", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHANNEL_ID"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        print(f"\n⚠️  Не установлены переменные окружения: {', '.join(missing_vars)}")
        print("Создайте файл .env на основе .env.example и заполните его")
        return
    
    try:
        # Проверка API ключа
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            print("❌ ОШИБКА: Не указан OPENROUTER_API_KEY в .env файле")
            print("Получите ключ на https://openrouter.ai/settings/keys")
            return
        
        print(f"✓ API ключ найден")
        
        # Создание и запуск crew
        print("\n🤖 Запуск команды агентов...")
        vietbot_crew = VietBotCrew()
        
        # Выполнение всех задач
        print("\n📋 Начало работы агентов...")
        result = vietbot_crew.crew().kickoff()
        
        # Сохранение результата
        result_file = save_result(result)
        
        # Получаем текст результата и парсим JSON
        result_text = str(result)
        print("\n📝 Результат работы агентов:")
        print("=" * 60)
        print(result_text)
        print("=" * 60)
        
        # Извлекаем данные из результата
        try:
            import re
            json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
            if json_match:
                post_data = json.loads(json_match.group())
                
                # Создаем понятное имя файла из текста поста
                final_text = post_data.get('final_post_text') or post_data.get('post_text', '')
                
                # Берем первые 3-5 слов из поста для имени файла
                words = re.findall(r'\w+', final_text)[:5]
                post_slug = '_'.join(words).lower()[:50]  # Ограничиваем длину
                
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                file_prefix = f"{timestamp}_{post_slug}"
                
                # Сохраняем текст с понятным именем
                output_dir = Path(__file__).parent / "../../output"
                output_dir.mkdir(exist_ok=True, parents=True)
                
                text_file = output_dir / f"{file_prefix}.txt"
                with open(text_file, 'w', encoding='utf-8') as f:
                    f.write(result_text)
                print(f"✓ Результат сохранен: {text_file.name}")
                
                # Генерация/получение изображения с тем же именем
                image_path = str(output_dir / f"{file_prefix}.png")
                use_async_generation = False
                
                # Стратегия 1: Попытка скачать из источника
                image_generator = ImageGenerator()
                image_ready = False
                
                if 'source_url' in post_data and post_data['source_url']:
                    print("\n📷 Попытка получить изображение из статьи...")
                    img_url = image_generator.extract_image_from_url(post_data['source_url'])
                    if img_url:
                        # Скачиваем и проверяем размер (мин 400x300)
                        if image_generator.download_image(img_url, image_path, min_width=400, min_height=300):
                            print(f"✓ Изображение из статьи получено и подходит")
                            image_ready = True
                        else:
                            print("⚠️  Изображение не подходит по размеру")
                
                # Стратегия 2: Если картинка из статьи не подошла - публикуем текст сразу, генерируем потом
                if not image_ready and 'image_prompt' in post_data:
                    print("\n⚠️  Картинка из статьи не найдена или мала")
                    print("📝 Публикую текст без картинки, генерация продолжится...")
                    use_async_generation = True
                    
                    # Публикуем текст БЕЗ картинки
                    if 'final_post_text' in post_data or 'post_text' in post_data:
                        final_text = post_data.get('final_post_text') or post_data.get('post_text')
                        
                        print("\n📤 Публикация текста в Telegram (без картинки)...")
                        publisher = TelegramPublisher()
                        if publisher.publish_post(None, final_text):
                            print("✅ Текст опубликован в @vietnam_lowlifer!")
                        else:
                            print("⚠️  Не удалось опубликовать")
                    
                    # Запускаем генерацию (может занять до 90 сек)
                    print("\n🎨 Генерация изображения через AI (может занять до 90 сек)...")
                    print("💡 Вы можете закрыть программу, пост уже опубликован")
                    
                    if generate_image(post_data['image_prompt'], image_path):
                        print(f"✓ Изображение сгенерировано: {image_path}")
                        print("💡 В следующий раз можете использовать это изображение вручную")
                    else:
                        print("⚠️  Генерация не удалась")
                    
                    image_ready = False  # Не публикуем повторно
                
                # Публикация с картинкой (если получили из статьи)
                if image_ready and not use_async_generation:
                    final_text = post_data.get('final_post_text') or post_data.get('post_text')
                    
                    print("\n📤 Публикация в Telegram...")
                    publisher = TelegramPublisher()
                    if publisher.publish_post(image_path, final_text):
                        print("✅ Пост опубликован в @vietnam_lowlifer!")
                    else:
                        print("⚠️  Не удалось опубликовать (проверьте права бота)")
        except Exception as e:
            print(f"⚠️  Ошибка обработки результата: {e}")
        
        print("\n" + "=" * 60)
        print("✓ Работа завершена успешно!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Ошибка: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
