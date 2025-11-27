"""Утилиты для работы с Telegram Bot API"""
import os
import asyncio
from typing import Optional
from telegram import Bot
from telegram.error import TelegramError


class TelegramPublisher:
    """Класс для публикации постов в Telegram канал"""
    
    def __init__(self):
        self.bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
        self.channel_id = os.getenv("TELEGRAM_CHANNEL_ID")
        self.bot = Bot(token=self.bot_token)
        
    def _convert_to_html(self, text: str) -> str:
        """Конвертировать markdown в HTML для Telegram"""
        import re
        # ** -> <b>
        text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
        # _ -> <i>
        text = re.sub(r'_(.+?)_', r'<i>\1</i>', text)
        # [text](url) -> <a href="url">text</a>
        text = re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2">\1</a>', text)
        return text
    
    async def send_photo(
        self, 
        photo_path: str, 
        caption: str,
        parse_mode: str = "HTML"
    ) -> bool:
        """
        Отправить фото с текстом в канал
        
        Args:
            photo_path: Путь к файлу изображения
            caption: Текст поста
            parse_mode: Режим парсинга (HTML или Markdown)
            
        Returns:
            True если успешно, False если ошибка
        """
        try:
            # Конвертируем markdown в HTML
            html_caption = self._convert_to_html(caption)
            
            with open(photo_path, 'rb') as photo:
                await self.bot.send_photo(
                    chat_id=self.channel_id,
                    photo=photo,
                    caption=html_caption,
                    parse_mode="HTML"
                )
            return True
        except TelegramError as e:
            print(f"Ошибка отправки в Telegram: {str(e)}")
            return False
        except FileNotFoundError:
            print(f"Файл не найден: {photo_path}")
            return False
    
    async def send_message(
        self, 
        text: str,
        parse_mode: str = "HTML"
    ) -> bool:
        """
        Отправить текстовое сообщение в канал
        
        Args:
            text: Текст сообщения
            parse_mode: Режим парсинга (HTML или Markdown)
            
        Returns:
            True если успешно, False если ошибка
        """
        try:
            # Конвертируем markdown в HTML
            html_text = self._convert_to_html(text)
            
            await self.bot.send_message(
                chat_id=self.channel_id,
                text=html_text,
                parse_mode="HTML"
            )
            return True
        except TelegramError as e:
            print(f"Ошибка отправки в Telegram: {str(e)}")
            return False
    
    def publish_post(self, photo_path: Optional[str], text: str) -> bool:
        """
        Синхронная обертка для публикации поста
        
        Args:
            photo_path: Путь к изображению (опционально)
            text: Текст поста
            
        Returns:
            True если успешно, False если ошибка
        """
        if photo_path:
            return asyncio.run(self.send_photo(photo_path, text))
        else:
            return asyncio.run(self.send_message(text))
