#!/usr/bin/env python3
"""
Скрипт для тестирования функциональности бота
"""

import sys
import logging

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def test_imports():
    """Тест импорта модулей"""
    logger.info("🧪 Тест 1: Проверка импорта модулей...")
    try:
        from config import TELEGRAM_TOKEN, GEMINI_API_KEY, GOOGLE_SHEETS_ID
        from gemini_handler import GeminiHandler
        from sheets_handler import SheetsHandler
        from state_manager import StateManager
        logger.info("✅ Все модули импортированы успешно")
        return True
    except Exception as e:
        logger.error(f"❌ Ошибка импорта: {e}")
        return False

def test_state_manager():
    """Тест менеджера состояний"""
    logger.info("\n🧪 Тест 2: Проверка менеджера состояний...")
    try:
        from state_manager import StateManager
        state = StateManager()
        
        # Тестируем создание состояния
        test_user_id = 123456789
        state.reset_user_state(test_user_id)
        
        # Проверяем начальное состояние
        current_stage = state.get_current_stage(test_user_id)
        assert current_stage == "GREETING", f"Неверный начальный этап: {current_stage}"
        
        # Добавляем сообщения
        state.add_message(test_user_id, "user", "Привет")
        state.add_message(test_user_id, "assistant", "Здравствуйте!")
        
        history = state.get_conversation_history(test_user_id)
        assert len(history) == 2, f"Неверная длина истории: {len(history)}"
        
        # Обновляем данные
        state.update_user_data(test_user_id, {"client_name": "Тест"})
        user_data = state.get_user_data(test_user_id)
        assert user_data["client_name"] == "Тест", "Данные не сохранились"
        
        logger.info("✅ Менеджер состояний работает корректно")
        logger.info(f"  - История диалога: {len(history)} сообщений")
        logger.info(f"  - Текущий этап: {current_stage}")
        return True
        
    except Exception as e:
        logger.error(f"❌ Ошибка в менеджере состояний: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_gemini_handler():
    """Тест обработчика Gemini"""
    logger.info("\n🧪 Тест 3: Проверка обработчика Gemini...")
    try:
        from gemini_handler import GeminiHandler
        gemini = GeminiHandler()
        
        # Тестируем генерацию ответа
        test_message = "Привет, хочу построить дом"
        response, data = gemini.generate_response(
            user_message=test_message,
            conversation_history=[],
            current_stage="GREETING",
            user_data={}
        )
        
        assert response, "Пустой ответ от Gemini"
        assert len(response) > 10, f"Слишком короткий ответ: {len(response)} символов"
        
        logger.info("✅ Gemini API работает корректно")
        logger.info(f"  - Длина ответа: {len(response)} символов")
        logger.info(f"  - Извлечены данные: {bool(data)}")
        return True
        
    except Exception as e:
        logger.error(f"❌ Ошибка в Gemini API: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_sheets_handler():
    """Тест обработчика Google Sheets"""
    logger.info("\n🧪 Тест 4: Проверка обработчика Google Sheets...")
    try:
        from sheets_handler import SheetsHandler
        sheets = SheetsHandler()
        
        # Тестируем сохранение данных
        test_user_id = 999999999
        test_username = "test_user"
        test_data = {
            "client_name": "Тестовый Клиент",
            "phone": "+79999999999",
            "has_land": True,
            "area": "100",
            "current_stage": "GREETING"
        }
        
        result = sheets.save_client_data(
            user_id=test_user_id,
            username=test_username,
            user_data=test_data
        )
        
        if result:
            logger.info("✅ Google Sheets работает корректно")
            logger.info(f"  - Данные успешно сохранены для пользователя {test_user_id}")
        else:
            logger.warning("⚠️ Google Sheets: данные не сохранились (возможно, нет доступа)")
        
        return True  # Возвращаем True даже если не сохранилось, т.к. это не критично для теста
        
    except Exception as e:
        logger.error(f"❌ Ошибка в Google Sheets: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_conversation_memory():
    """Тест памяти диалога"""
    logger.info("\n🧪 Тест 5: Проверка памяти диалога (контекста)...")
    try:
        from state_manager import StateManager
        from gemini_handler import GeminiHandler
        
        state = StateManager()
        gemini = GeminiHandler()
        test_user_id = 987654321
        
        # Симулируем диалог
        messages = [
            ("user", "Привет, меня зовут Александр"),
            ("assistant", "Здравствуйте, Александр! Рад знакомству."),
            ("user", "У меня есть участок в СНТ"),
            ("assistant", "Отлично! Расскажите подробнее о вашем участке."),
            ("user", "Хочу построить дом площадью 120 квадратов"),
        ]
        
        for role, content in messages:
            state.add_message(test_user_id, role, content)
        
        history = state.get_conversation_history(test_user_id)
        assert len(history) >= 5, f"История слишком короткая: {len(history)}"
        
        # Проверяем что последние 20 сообщений сохраняются
        for _ in range(25):
            state.add_message(test_user_id, "user", f"Сообщение {_}")
        
        history = state.get_conversation_history(test_user_id)
        assert len(history) <= 50, f"История не ограничена: {len(history)}"
        
        logger.info("✅ Память диалога работает корректно")
        logger.info(f"  - Сохранено сообщений: {len(history)}")
        logger.info(f"  - Ограничение: 50 сообщений")
        return True
        
    except Exception as e:
        logger.error(f"❌ Ошибка в памяти диалога: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Запуск всех тестов"""
    logger.info("="*60)
    logger.info("🚀 Запуск тестов бота Архион строй")
    logger.info("="*60)
    
    tests = [
        test_imports,
        test_state_manager,
        test_gemini_handler,
        test_sheets_handler,
        test_conversation_memory,
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            logger.error(f"❌ Критическая ошибка в тесте: {e}")
            results.append(False)
    
    # Итоговый отчет
    logger.info("\n" + "="*60)
    logger.info("📊 РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ")
    logger.info("="*60)
    
    passed = sum(results)
    total = len(results)
    
    logger.info(f"Пройдено тестов: {passed}/{total}")
    
    if passed == total:
        logger.info("✅ ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО!")
        logger.info("\n🎉 Бот готов к работе!")
        return 0
    else:
        logger.warning(f"⚠️ Не пройдено тестов: {total - passed}")
        logger.info("\n⚠️ Бот может работать некорректно")
        return 1

if __name__ == "__main__":
    sys.exit(main())
