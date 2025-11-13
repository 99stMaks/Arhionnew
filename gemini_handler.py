
"""
Модуль для работы с Google Gemini API
"""

import google.generativeai as genai
import json
import re
import logging
from typing import Dict, List, Tuple, Optional
from config import GEMINI_API_KEY, SYSTEM_PROMPT

logger = logging.getLogger(__name__)

class GeminiHandler:
    def __init__(self):
        """Инициализация Gemini API"""
        genai.configure(api_key=GEMINI_API_KEY)
        
        # Настройки генерации
        self.generation_config = {
            "temperature": 0.9,
            "top_p": 0.95,
            "top_k": 40,
            "max_output_tokens": 2048,
        }
        
        # Настройки безопасности
        self.safety_settings = [
            {
                "category": "HARM_CATEGORY_HARASSMENT",
                "threshold": "BLOCK_NONE"
            },
            {
                "category": "HARM_CATEGORY_HATE_SPEECH",
                "threshold": "BLOCK_NONE"
            },
            {
                "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                "threshold": "BLOCK_NONE"
            },
            {
                "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                "threshold": "BLOCK_NONE"
            },
        ]
        
        # Инициализация модели
        self.model = genai.GenerativeModel(
            model_name="gemini-2.0-flash",
            generation_config=self.generation_config,
            safety_settings=self.safety_settings
        )
    
    def generate_response(
        self, 
        user_message: str, 
        conversation_history: List[Dict[str, str]], 
        current_stage: str,
        user_data: Dict
    ) -> Tuple[str, Optional[Dict]]:
        """
        Генерация ответа с учетом контекста
        
        Args:
            user_message: Сообщение от пользователя
            conversation_history: История диалога
            current_stage: Текущий этап диалога
            user_data: Собранные данные о клиенте
        
        Returns:
            Tuple[str, Optional[Dict]]: (ответ бота, извлеченные данные)
        """
        try:
            # Формируем промпт с контекстом
            context_prompt = self._build_context_prompt(
                user_message,
                conversation_history,
                current_stage,
                user_data
            )
            
            # Генерация ответа
            response = self.model.generate_content(context_prompt)
            
            # Извлечение текста и данных
            response_text = response.text
            extracted_data = self._extract_data(response_text)
            
            # Очистка ответа от JSON блока
            clean_response = self._clean_response(response_text)
            
            return clean_response, extracted_data
            
        except Exception as e:
            logger.error(f"Ошибка при генерации ответа Gemini: {e}", exc_info=True)
            return "Извините, произошла ошибка. Попробуйте еще раз.", None
    
    def _build_context_prompt(
        self,
        user_message: str,
        conversation_history: List[Dict[str, str]],
        current_stage: str,
        user_data: Dict
    ) -> str:
        """Формирование промпта с контекстом"""
        
        # История диалога (последние 20 сообщений для лучшего контекста)
        history_text = "\n".join([
            f"{'Клиент' if msg['role'] == 'user' else 'Менеджер'}: {msg['content']}"
            for msg in conversation_history[-20:]  # Последние 20 сообщений
        ])
        
        # Собранные данные с понятными названиями
        data_labels = {
            "client_name": "Имя клиента",
            "phone": "Телефон",
            "has_land": "Наличие участка",
            "cadastral_number": "Кадастровый номер",
            "land_type": "ВРИ",
            "utilities": "Коммуникации",
            "has_project": "Наличие проекта",
            "area": "Площадь дома",
            "bedrooms": "Количество спален",
            "kitchen_living": "Кухня-гостиная",
            "bathrooms": "Количество санузлов",
            "floors": "Этажность",
            "wall_material": "Материал стен",
            "wall_thickness": "Толщина стен",
            "finance_source": "Источник финансирования",
            "mortgage_approved": "Ипотека одобрена",
            "start_timeline": "Срок начала строительства",
            "needs_gpzu": "Нужен ГПЗУ",
            "objections": "Возражения",
            "selected_package": "Выбранная комплектация",
            "estimated_cost": "Примерная стоимость"
        }
        
        collected_data_lines = []
        for key, value in user_data.items():
            if value is not None and value != "":
                label = data_labels.get(key, key)
                collected_data_lines.append(f"✓ {label}: {value}")
        
        collected_data = "\n".join(collected_data_lines) if collected_data_lines else "Пока нет собранных данных"
        
        # Анализируем какие вопросы уже были заданы
        asked_questions = self._analyze_asked_questions(conversation_history, user_data)
        
        # Полный промпт
        prompt = f"""{SYSTEM_PROMPT}

═══════════════════════════════════════════════════════════════
ТЕКУЩИЙ ЭТАП ДИАЛОГА: {current_stage}
═══════════════════════════════════════════════════════════════

📊 УЖЕ СОБРАННЫЕ ДАННЫЕ О КЛИЕНТЕ:
{collected_data}

🚨 ВОПРОСЫ, КОТОРЫЕ УЖЕ БЫЛИ ЗАДАНЫ (НЕ ПОВТОРЯЙ ИХ!):
{asked_questions}

═══════════════════════════════════════════════════════════════
📜 ПОЛНАЯ ИСТОРИЯ ДИАЛОГА:
{history_text if history_text else "Это первое сообщение в диалоге"}
═══════════════════════════════════════════════════════════════

💬 НОВОЕ СООБЩЕНИЕ ОТ КЛИЕНТА:
{user_message}

═══════════════════════════════════════════════════════════════
🎯 КРИТИЧЕСКИ ВАЖНЫЕ ИНСТРУКЦИИ:

1. 🚨🚨🚨 ВНИМАТЕЛЬНО ИЗУЧИ РАЗДЕЛ "УЖЕ СОБРАННЫЕ ДАННЫЕ" - НЕ СПРАШИВАЙ ПОВТОРНО ТО, ЧТО УЖЕ ИЗВЕСТНО!
2. 🚨🚨🚨 ВНИМАТЕЛЬНО ИЗУЧИ РАЗДЕЛ "ВОПРОСЫ, КОТОРЫЕ УЖЕ БЫЛИ ЗАДАНЫ" - НЕ ПОВТОРЯЙ ЭТИ ВОПРОСЫ!
3. 🚨 НЕ ПРИВЕТСТВУЙ ПОВТОРНО! Если в истории уже есть приветствие - просто продолжай разговор
4. 🚨 НЕ ИСПОЛЬЗУЙ "Здравствуйте, [Имя]!" если диалог уже начался - это выглядит неестественно
5. Ответь на сообщение клиента естественно и по существу
6. Учитывай текущий этап диалога и веди к следующему этапу
7. Если клиент дал новую информацию - извлеки её в JSON
8. Задавай максимум 1-2 новых вопроса за раз
9. Используй имя клиента РЕДКО (не в каждом сообщении)
10. Будь живым человеком, ведущим естественный разговор

Теперь ответь клиенту (помни - не повторяй уже заданные вопросы!):"""
        
        return prompt
    
    def _analyze_asked_questions(self, conversation_history: List[Dict[str, str]], user_data: Dict) -> str:
        """Анализ уже заданных вопросов"""
        asked_topics = []
        
        # Анализируем на основе собранных данных
        if user_data.get("client_name"):
            asked_topics.append("✗ Имя клиента (УЖЕ ИЗВЕСТНО)")
        if user_data.get("phone"):
            asked_topics.append("✗ Телефон (УЖЕ ИЗВЕСТЕН)")
        if user_data.get("has_land") is not None:
            asked_topics.append("✗ Наличие участка (УЖЕ ИЗВЕСТНО)")
        if user_data.get("cadastral_number"):
            asked_topics.append("✗ Кадастровый номер (УЖЕ ИЗВЕСТЕН)")
        if user_data.get("land_type"):
            asked_topics.append("✗ ВРИ участка (УЖЕ ИЗВЕСТЕН)")
        if user_data.get("has_project") is not None:
            asked_topics.append("✗ Наличие проекта (УЖЕ ИЗВЕСТНО)")
        if user_data.get("area"):
            asked_topics.append("✗ Площадь дома (УЖЕ ИЗВЕСТНА)")
        if user_data.get("bedrooms"):
            asked_topics.append("✗ Количество спален (УЖЕ ИЗВЕСТНО)")
        if user_data.get("floors"):
            asked_topics.append("✗ Этажность (УЖЕ ИЗВЕСТНА)")
        if user_data.get("wall_material"):
            asked_topics.append("✗ Материал стен (УЖЕ ИЗВЕСТЕН)")
        if user_data.get("wall_thickness"):
            asked_topics.append("✗ Толщина стен (УЖЕ ИЗВЕСТНА)")
        if user_data.get("finance_source"):
            asked_topics.append("✗ Источник финансирования (УЖЕ ИЗВЕСТЕН)")
        if user_data.get("start_timeline"):
            asked_topics.append("✗ Сроки начала строительства (УЖЕ ИЗВЕСТНЫ)")
        
        # Проверяем приветствие в истории
        if len(conversation_history) > 0:
            asked_topics.append("✗ Приветствие (УЖЕ БЫЛО В НАЧАЛЕ ДИАЛОГА - НЕ ПОВТОРЯЙ!)")
        
        return "\n".join(asked_topics) if asked_topics else "Пока нет заданных вопросов"
    
    def _extract_data(self, response_text: str) -> Optional[Dict]:
        """Извлечение структурированных данных из ответа"""
        try:
            # Ищем JSON между маркерами [DATA] и [/DATA]
            match = re.search(r'\[DATA\](.*?)\[/DATA\]', response_text, re.DOTALL)
            if match:
                json_str = match.group(1).strip()
                data = json.loads(json_str)
                return data
            return None
        except Exception as e:
            logger.error(f"Ошибка при извлечении данных: {e}")
            return None
    
    def _clean_response(self, response_text: str) -> str:
        """Очистка ответа от служебной информации"""
        # Удаляем JSON блок
        clean_text = re.sub(r'\[DATA\].*?\[/DATA\]', '', response_text, flags=re.DOTALL)
        # Удаляем лишние пробелы
        clean_text = clean_text.strip()
        return clean_text
    
    def calculate_price(self, area: float, package: str) -> Dict:
        """
        Расчет стоимости строительства
        
        Args:
            area: Площадь дома в м²
            package: Комплектация (СТАНДАРТ/КОНТУР/ОСНОВА)
        
        Returns:
            Dict с расчетом
        """
        # Базовые цены за м²
        prices = {
            "СТАНДАРТ": {"min": 40000, "max": 42000},
            "КОНТУР": {"min": 62000, "max": 68000},
            "ОСНОВА": {"min": 70000, "max": 74000}
        }
        
        if package not in prices:
            return None
        
        price_range = prices[package]
        min_cost = area * price_range["min"]
        max_cost = area * price_range["max"]
        avg_cost = (min_cost + max_cost) / 2
        
        return {
            "package": package,
            "area": area,
            "min_cost": min_cost,
            "max_cost": max_cost,
            "avg_cost": avg_cost,
            "price_per_sqm": f"{price_range['min']:,}-{price_range['max']:,} руб/м²"
        }
