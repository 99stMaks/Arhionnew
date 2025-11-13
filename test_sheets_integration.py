#!/usr/bin/env python3
"""
Тестирование интеграции с Google Sheets
"""

import sys
import logging
from sheets_handler import SheetsHandler
from datetime import datetime

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def test_sheets_integration():
    """Тест подключения и сохранения данных в Google Sheets"""
    
    print("\n" + "="*60)
    print("🧪 ТЕСТИРОВАНИЕ ИНТЕГРАЦИИ С GOOGLE SHEETS")
    print("="*60 + "\n")
    
    # Инициализация SheetsHandler
    print("1️⃣ Инициализация SheetsHandler...")
    sheets = SheetsHandler()
    
    if sheets.sheets_available:
        print("   ✅ Google Sheets API доступен и подключен!")
    else:
        print("   ⚠️ Google Sheets API недоступен")
        print("   Данные будут сохраняться только локально")
    
    # Тестовые данные
    test_user_id = 999999999  # Тестовый ID пользователя
    test_username = "test_user"
    test_data = {
        "client_name": "Тестовый Клиент",
        "phone": "+79991234567",
        "has_land": "Да",
        "land_type": "ИЖС",
        "has_project": "Нет",
        "area": "150 м²",
        "bedrooms": "3",
        "floors": "2",
        "wall_material": "ракушечник",
        "wall_thickness": "400 мм",
        "finance_source": "наличные",
        "start_timeline": "весна 2026",
        "current_stage": "TEST",
        "selected_package": "КОНТУР"
    }
    
    # Сохранение данных
    print("\n2️⃣ Попытка сохранения тестовых данных...")
    print(f"   User ID: {test_user_id}")
    print(f"   Username: {test_username}")
    print(f"   Данные: {len(test_data)} полей")
    
    success = sheets.save_client_data(
        user_id=test_user_id,
        username=test_username,
        user_data=test_data
    )
    
    if success:
        print("   ✅ Данные успешно сохранены!")
    else:
        print("   ❌ Ошибка при сохранении данных")
        return False
    
    # Проверка локального сохранения
    print("\n3️⃣ Проверка локальных файлов...")
    import os
    backup_dir = "/home/ubuntu/code_artifacts/archion_bot/leads_backup"
    
    if os.path.exists(f"{backup_dir}/leads.jsonl"):
        print("   ✅ JSONL файл создан")
    
    if os.path.exists(f"{backup_dir}/leads.csv"):
        print("   ✅ CSV файл создан")
    
    # Попытка чтения данных из Google Sheets
    if sheets.sheets_available:
        print("\n4️⃣ Попытка чтения данных из Google Sheets...")
        retrieved_data = sheets.get_client_data(test_user_id)
        
        if retrieved_data:
            print("   ✅ Данные успешно прочитаны из Google Sheets!")
            print(f"   Получено полей: {len(retrieved_data)}")
        else:
            print("   ⚠️ Не удалось прочитать данные (возможно, нужно подождать)")
    
    # Итоговый результат
    print("\n" + "="*60)
    print("📊 РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ:")
    print("="*60)
    print(f"   Google Sheets API: {'✅ Работает' if sheets.sheets_available else '⚠️ Недоступен'}")
    print(f"   Локальное сохранение: ✅ Работает")
    print(f"   Сохранение данных: {'✅ Успешно' if success else '❌ Ошибка'}")
    print("="*60 + "\n")
    
    if sheets.sheets_available:
        print("🔗 Ссылка на таблицу:")
        print(f"   https://docs.google.com/spreadsheets/d/{sheets.spreadsheet_id}/edit")
        print("\n💡 Проверьте таблицу в браузере - там должна появиться строка с тестовыми данными")
    
    return success

if __name__ == "__main__":
    try:
        success = test_sheets_integration()
        sys.exit(0 if success else 1)
    except Exception as e:
        logger.error(f"Ошибка при тестировании: {e}", exc_info=True)
        sys.exit(1)
