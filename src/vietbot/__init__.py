"""Инициализация пакета VietBot"""
from .crew import VietBotCrew
from .tools import OpenRouterClient, TelegramPublisher, ImageGenerator

__version__ = "0.1.0"
__all__ = ["VietBotCrew", "OpenRouterClient", "TelegramPublisher", "ImageGenerator"]
