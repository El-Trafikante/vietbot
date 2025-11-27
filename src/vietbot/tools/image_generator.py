"""Утилиты для генерации изображений"""
import os
import requests
from typing import Optional
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO


class ImageGenerator:
    """Класс для генерации изображений с помощью AI"""
    
    def __init__(self):
        # Используем бесплатный Pollinations.ai API
        self.api_url = "https://image.pollinations.ai/prompt/{prompt}"
        
    def generate_from_prompt(
        self, 
        prompt: str, 
        output_path: str,
        width: int = 1280,
        height: int = 720
    ) -> bool:
        """
        Генерировать изображение из текстового промпта через Pollinations.ai
        
        Args:
            prompt: Текстовое описание изображения (на английском)
            output_path: Путь для сохранения изображения
            width: Ширина изображения
            height: Высота изображения
            
        Returns:
            True если успешно, False если ошибка
        """
        try:
            print(f"🎨 Генерация изображения через Pollinations.ai...")
            print(f"Промпт: {prompt[:100]}...")
            print("⏳ Ожидание генерации (может занять до 90 секунд)...")
            
            # Кодируем промпт для URL
            import urllib.parse
            encoded_prompt = urllib.parse.quote(prompt)
            
            # Формируем URL с параметрами
            url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width={width}&height={height}&nologo=true"
            
            # Запрашиваем изображение с увеличенным timeout
            response = requests.get(url, timeout=90)
            response.raise_for_status()
            
            # Сохраняем изображение
            image = Image.open(BytesIO(response.content))
            image.save(output_path)
            
            print(f"✓ Изображение сохранено: {output_path}")
            return True
            
        except Exception as e:
            print(f"✗ Ошибка генерации изображения: {e}")
            # Создаем заглушку
            return self._create_placeholder(output_path, width, height)
    
    def _create_placeholder(
        self, 
        output_path: str, 
        width: int, 
        height: int
    ) -> bool:
        """Создать заглушку изображения с текстом"""
        try:
            img = Image.new('RGB', (width, height), color=(73, 109, 137))
            draw = ImageDraw.Draw(img)
            
            # Добавляем текст
            text = "Vietnam News"
            # Используем стандартный шрифт
            try:
                font = ImageFont.truetype("arial.ttf", 60)
            except:
                font = ImageFont.load_default()
            
            # Центрируем текст
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            x = (width - text_width) // 2
            y = (height - text_height) // 2
            
            draw.text((x, y), text, fill=(255, 255, 255), font=font)
            img.save(output_path)
            
            print(f"⚠️  Создана заглушка (Pollinations недоступен): {output_path}")
            return True
        except Exception as e:
            print(f"Ошибка создания заглушки: {e}")
            return False
    
    def download_image(self, url: str, output_path: str, min_width: int = 400, min_height: int = 300) -> bool:
        """
        Скачать изображение из URL
        
        Args:
            url: URL изображения
            output_path: Путь для сохранения
            min_width: Минимальная ширина (по умолчанию 400px)
            min_height: Минимальная высота (по умолчанию 300px)
            
        Returns:
            True если успешно и размер подходит, False если ошибка или маленькое
        """
        try:
            print(f"📷 Скачивание изображения из статьи...")
            
            response = requests.get(url, timeout=30, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            response.raise_for_status()
            
            # Открываем и проверяем изображение
            image = Image.open(BytesIO(response.content))
            
            # Проверяем размер
            width, height = image.size
            print(f"  Размер изображения: {width}x{height}")
            
            if width < min_width or height < min_height:
                print(f"  ✗ Изображение слишком маленькое (мин. {min_width}x{min_height})")
                return False
            
            # Изменяем размер до 1280x720 для Telegram
            image.thumbnail((1280, 720), Image.Resampling.LANCZOS)
            image.save(output_path)
            
            print(f"✓ Изображение скачано и подходит: {output_path}")
            return True
            
        except Exception as e:
            print(f"✗ Ошибка скачивания: {e}")
            return False
    
    def extract_image_from_url(self, article_url: str) -> Optional[str]:
        """
        Извлечь URL первого изображения из статьи
        
        Args:
            article_url: URL статьи
            
        Returns:
            URL изображения или None
        """
        try:
            from bs4 import BeautifulSoup
            
            print(f"🔍 Поиск изображения в статье...")
            
            response = requests.get(article_url, timeout=15, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Ищем Open Graph image
            og_image = soup.find('meta', property='og:image')
            if og_image and og_image.get('content'):
                print(f"✓ Найдено OG изображение")
                return og_image['content']
            
            # Ищем первое большое изображение
            for img in soup.find_all('img'):
                src = img.get('src') or img.get('data-src')
                if src and ('http' in src or src.startswith('/')):
                    # Полный URL
                    if not src.startswith('http'):
                        from urllib.parse import urljoin
                        src = urljoin(article_url, src)
                    print(f"✓ Найдено изображение в статье")
                    return src
            
            print("⚠️  Изображение в статье не найдено")
            return None
            
        except Exception as e:
            print(f"✗ Ошибка извлечения изображения: {e}")
            return None
