"""VietBot Crew - команда AI агентов для создания постов о Вьетнаме"""
import os
import yaml
from pathlib import Path
from crewai import Agent, Task, Crew, Process, LLM
from crewai.project import CrewBase, agent, task, crew
from dotenv import load_dotenv

from vietbot.tools import OpenRouterClient, TelegramPublisher, ImageGenerator


# Загрузка переменных окружения
load_dotenv()


@CrewBase
class VietBotCrew:
    """VietBot crew для автоматизации создания и публикации постов"""
    
    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"
    
    def __init__(self):
        """Инициализация crew с настройками LLM"""
        self.openrouter_client = OpenRouterClient()
        self.telegram_publisher = TelegramPublisher()
        self.image_generator = ImageGenerator()
        
        # Настройка LLM для всех агентов с fallback
        api_key = os.getenv("OPENROUTER_API_KEY")
        
        # Список моделей для попытки (от дешевых к платным)
        models = [
            ("openrouter/openai/gpt-4o-mini", "GPT-4o Mini (дешёвая)"),
            ("openrouter/anthropic/claude-3-haiku", "Claude 3 Haiku (быстрая)"),
            ("openrouter/google/gemini-flash-1.5", "Gemini Flash (бесплатная квота)")
        ]
        
        self.llm = None
        last_error = None
        
        for model_name, description in models:
            try:
                print(f"🔄 Попытка подключения: {description}")
                
                # Пробный запрос
                test_llm = LLM(
                    model=model_name,
                    api_key=api_key,
                    base_url="https://openrouter.ai/api/v1",
                    temperature=0.7,
                    max_tokens=2000,
                    timeout=30
                )
                
                # Простой тест
                import litellm
                litellm.completion(
                    model=model_name,
                    api_key=api_key,
                    base_url="https://openrouter.ai/api/v1",
                    messages=[{"role": "user", "content": "test"}],
                    max_tokens=10,
                    timeout=10
                )
                
                self.llm = test_llm
                print(f"✓ Подключено: {description}")
                break
                
            except Exception as e:
                last_error = e
                print(f"✗ {description} недоступна: {str(e)[:100]}")
                continue
        
        if not self.llm:
            print("\n❌ Все модели OpenRouter недоступны!")
            print(f"Последняя ошибка: {last_error}")
            print("\n💡 Возможные причины:")
            print("  1. Проблема с API ключом OpenRouter")
            print("  2. Сервер OpenRouter перегружен (ошибка 500)")
            print("  3. Недостаточно средств на балансе")
            print("\n🔧 Решения:")
            print("  1. Проверьте API ключ на https://openrouter.ai/settings/keys")
            print("  2. Попробуйте через 5-10 минут")
            print("  3. Пополните баланс на https://openrouter.ai/settings/billing")
            raise Exception(f"Не удалось подключиться ни к одной модели. Последняя ошибка: {last_error}")
    
    @agent
    def news_researcher(self) -> Agent:
        """Агент для поиска новостей о Вьетнаме"""
        return Agent(
            config=self.agents_config['news_researcher'],
            llm=self.llm,
            verbose=True
        )
    
    @agent
    def content_writer(self) -> Agent:
        """Агент для написания текста поста"""
        return Agent(
            config=self.agents_config['content_writer'],
            llm=self.llm,
            verbose=True
        )
    
    @agent
    def image_designer(self) -> Agent:
        """Агент для создания промптов для изображений"""
        return Agent(
            config=self.agents_config['image_designer'],
            llm=self.llm,
            verbose=True
        )
    
    @agent
    def telegram_publisher_agent(self) -> Agent:
        """Агент для публикации в Telegram"""
        return Agent(
            config=self.agents_config['telegram_publisher'],
            llm=self.llm,
            verbose=True,
            allow_delegation=True
        )
    
    @task
    def research_vietnam_news(self) -> Task:
        """Задача поиска новостей"""
        return Task(
            config=self.tasks_config['research_vietnam_news'],
            agent=self.news_researcher()
        )
    
    @task
    def create_post_content(self) -> Task:
        """Задача создания контента"""
        return Task(
            config=self.tasks_config['create_post_content'],
            agent=self.content_writer()
        )
    
    @task
    def design_post_image(self) -> Task:
        """Задача создания промпта для изображения"""
        return Task(
            config=self.tasks_config['design_post_image'],
            agent=self.image_designer()
        )
    
    @task
    def prepare_publication(self) -> Task:
        """Задача подготовки к публикации"""
        return Task(
            config=self.tasks_config['prepare_publication'],
            agent=self.telegram_publisher_agent()
        )
    
    @crew
    def crew(self) -> Crew:
        """Создание crew с последовательным процессом"""
        return Crew(
            agents=self.agents,  # Автоматически из @agent декораторов
            tasks=self.tasks,    # Автоматически из @task декораторов
            process=Process.sequential,  # Последовательное выполнение
            verbose=True,
        )
