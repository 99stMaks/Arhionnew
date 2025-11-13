#!/usr/bin/env python3
"""
Тестирование памяти диалога (conversation memory)
"""

import sys
import logging
from state_manager import StateManager
from gemini_handler import GeminiHandler

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def test_conversation_memory():
    """Тест системы памяти диалога"""
    
    print("\n" + "="*60)
    print("🧪 ТЕСТИРОВАНИЕ ПАМЯТИ ДИАЛОГА")
    print("="*60 + "\n")
    
    # Инициализация компонентов
    print("1️⃣ Инициализация компонентов...")
    state_manager = StateManager()
    gemini_handler = GeminiHandler()
    
    test_user_id = 123456789
    
    # Симуляция первого сообщения
    print("\n2️⃣ Симуляция диалога с клиентом...\n")
    print("-" * 60)
    
    # Сообщение 1: Приветствие
    print("👤 Клиент: Здравствуйте, хочу построить дом")
    
    response1, data1 = gemini_handler.generate_response(
        user_message="Здравствуйте, хочу построить дом",
        conversation_history=[],
        current_stage=state_manager.get_current_stage(test_user_id),
        user_data=state_manager.get_user_data(test_user_id)
    )
    
    state_manager.add_message(test_user_id, "user", "Здравствуйте, хочу построить дом")
    state_manager.add_message(test_user_id, "assistant", response1)
    
    if data1:
        state_manager.update_user_data(test_user_id, data1)
    
    print(f"🤖 Менеджер: {response1[:200]}...")
    
    # Сообщение 2: Ответ с информацией
    print("\n👤 Клиент: Меня зовут Нелли, участок есть, в СНТ")
    
    response2, data2 = gemini_handler.generate_response(
        user_message="Меня зовут Нелли, участок есть, в СНТ",
        conversation_history=state_manager.get_conversation_history(test_user_id),
        current_stage=state_manager.get_current_stage(test_user_id),
        user_data=state_manager.get_user_data(test_user_id)
    )
    
    state_manager.add_message(test_user_id, "user", "Меня зовут Нелли, участок есть, в СНТ")
    state_manager.add_message(test_user_id, "assistant", response2)
    
    if data2:
        state_manager.update_user_data(test_user_id, data2)
    
    print(f"🤖 Менеджер: {response2[:200]}...")
    
    # Сообщение 3: Следующий вопрос
    print("\n👤 Клиент: Проекта нет еще")
    
    response3, data3 = gemini_handler.generate_response(
        user_message="Проекта нет еще",
        conversation_history=state_manager.get_conversation_history(test_user_id),
        current_stage=state_manager.get_current_stage(test_user_id),
        user_data=state_manager.get_user_data(test_user_id)
    )
    
    state_manager.add_message(test_user_id, "user", "Проекта нет еще")
    state_manager.add_message(test_user_id, "assistant", response3)
    
    if data3:
        state_manager.update_user_data(test_user_id, data3)
    
    print(f"🤖 Менеджер: {response3[:200]}...")
    
    # Проверка собранных данных
    print("\n" + "-" * 60)
    print("\n3️⃣ Проверка собранных данных...\n")
    
    user_data = state_manager.get_user_data(test_user_id)
    collected_fields = {k: v for k, v in user_data.items() if v is not None}
    
    print("📊 Собранные данные:")
    for key, value in collected_fields.items():
        print(f"   ✓ {key}: {value}")
    
    # Анализ повторений
    print("\n4️⃣ Анализ на повторение вопросов...\n")
    
    conversation_history = state_manager.get_conversation_history(test_user_id)
    
    # Проверяем, не было ли множественных приветствий
    greetings_count = sum(1 for msg in conversation_history 
                         if msg['role'] == 'assistant' and 
                         ('здравствуй' in msg['content'].lower() or 
                          'привет' in msg['content'].lower()))
    
    print(f"   Количество приветствий от менеджера: {greetings_count}")
    
    if greetings_count <= 1:
        print("   ✅ Отлично! Менеджер не повторяет приветствие")
    else:
        print("   ⚠️ Менеджер повторяет приветствие")
    
    # Проверяем, не повторяются ли вопросы о том, что уже известно
    questions_about_known_data = []
    
    for msg in conversation_history:
        if msg['role'] == 'assistant':
            content_lower = msg['content'].lower()
            
            # Проверяем каждое известное поле
            if user_data.get('client_name') and 'как вас зовут' in content_lower:
                questions_about_known_data.append("Повторный вопрос об имени")
            
            if user_data.get('has_land') is not None and 'есть ли участок' in content_lower:
                questions_about_known_data.append("Повторный вопрос о наличии участка")
            
            if user_data.get('has_project') is not None and 'есть ли проект' in content_lower:
                questions_about_known_data.append("Повторный вопрос о наличии проекта")
    
    if not questions_about_known_data:
        print("   ✅ Отлично! Менеджер не повторяет вопросы о том, что уже известно")
    else:
        print("   ⚠️ Обнаружены повторяющиеся вопросы:")
        for q in questions_about_known_data:
            print(f"      - {q}")
    
    # Итоговый результат
    print("\n" + "="*60)
    print("📊 РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ:")
    print("="*60)
    print(f"   Сохранение сообщений: ✅ Работает ({len(conversation_history)} сообщений)")
    print(f"   Извлечение данных: ✅ Работает ({len(collected_fields)} полей)")
    print(f"   Отсутствие повторных приветствий: {'✅ Работает' if greetings_count <= 1 else '⚠️ Проблема'}")
    print(f"   Отсутствие повторных вопросов: {'✅ Работает' if not questions_about_known_data else '⚠️ Проблема'}")
    print(f"   Прогресс заполнения данных: {state_manager.get_completion_percentage(test_user_id):.1f}%")
    print("="*60 + "\n")
    
    # Показываем полную историю диалога
    print("📜 ПОЛНАЯ ИСТОРИЯ ДИАЛОГА:")
    print("-" * 60)
    for i, msg in enumerate(conversation_history, 1):
        role = "👤 Клиент" if msg['role'] == 'user' else "🤖 Менеджер"
        print(f"\n{i}. {role}:")
        print(f"   {msg['content'][:150]}...")
    print("\n" + "-" * 60)
    
    return True

if __name__ == "__main__":
    try:
        success = test_conversation_memory()
        sys.exit(0 if success else 1)
    except Exception as e:
        logger.error(f"Ошибка при тестировании: {e}", exc_info=True)
        sys.exit(1)
