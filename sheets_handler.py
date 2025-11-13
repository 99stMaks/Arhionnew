
"""
Модуль для работы с Google Sheets API
"""

import json
from datetime import datetime
from typing import Dict, Optional
import logging
import os
from config import GOOGLE_SHEETS_ID

logger = logging.getLogger(__name__)

class SheetsHandler:
    def __init__(self):
        """Инициализация Google Sheets API"""
        self.spreadsheet_id = GOOGLE_SHEETS_ID
        self.sheet_name = "Лист1"  # Основной лист для хранения лидов
        self.service = None
        self.sheets_available = False
        
        try:
            # Пытаемся инициализировать Google Sheets API
            self._init_service()
            if self.service:
                logger.info("✅ Google Sheets API подключен успешно")
                self.sheets_available = True
            else:
                logger.warning("⚠️ Google Sheets недоступен - будет использоваться только локальное сохранение")
        except Exception as e:
            logger.warning(f"⚠️ Google Sheets недоступен ({e}) - будет использоваться только локальное сохранение")
    
    def _init_service(self):
        """Инициализация Google Sheets API сервиса"""
        try:
            from google.oauth2.credentials import Credentials
            from googleapiclient.discovery import build
            
            # Проверяем наличие файла с токенами
            auth_file = '/home/ubuntu/.config/abacusai_auth_secrets.json'
            if not os.path.exists(auth_file):
                logger.debug("OAuth файл не найден")
                return
            
            # Загружаем токены OAuth
            with open(auth_file, 'r') as f:
                secrets = json.load(f)
                google_creds = secrets.get('googledriveuser', {}).get('secrets', {})
                access_token = google_creds.get('access_token', {}).get('value')
            
            if not access_token:
                logger.debug("Google OAuth токен не найден")
                return
            
            # Создаем credentials и service
            credentials = Credentials(token=access_token)
            self.service = build('sheets', 'v4', credentials=credentials, cache_discovery=False)
            
        except ImportError:
            logger.debug("Google API библиотеки не установлены")
        except Exception as e:
            logger.debug(f"Не удалось инициализировать Google Sheets API: {e}")
    
    def _find_user_row(self, user_id: int) -> Optional[int]:
        """Поиск строки пользователя по User ID"""
        if not self.service:
            return None
            
        try:
            # Читаем колонку B (User ID)
            result = self.service.spreadsheets().values().get(
                spreadsheetId=self.spreadsheet_id,
                range=f'{self.sheet_name}!B:B'
            ).execute()
            
            values = result.get('values', [])
            
            # Ищем строку с данным user_id (начиная со строки 2, так как строка 1 - заголовки)
            for i, row in enumerate(values[1:], start=2):
                if row and str(row[0]) == str(user_id):
                    return i
            
            return None
            
        except Exception as e:
            logger.error(f"Ошибка при поиске пользователя в Google Sheets: {e}")
            return None
    
    def save_client_data(
        self, 
        user_id: int,
        username: str,
        user_data: Dict
    ) -> bool:
        """
        Сохранение данных клиента в Google Sheets
        
        Args:
            user_id: Telegram user ID
            username: Telegram username
            user_data: Словарь с данными клиента
        
        Returns:
            bool: успешность операции
        """
        # Сначала всегда сохраняем локально как резервный способ
        self._save_locally(user_id, username, user_data)
        
        # Пытаемся сохранить в Google Sheets если сервис доступен
        if not self.service or not self.sheets_available:
            logger.debug("Google Sheets недоступен - используется только локальное сохранение")
            return True
        
        try:
            # Формируем данные для строки
            row_data = self._format_row_data(user_id, username, user_data)
            
            # Ищем существующую строку пользователя
            user_row = self._find_user_row(user_id)
            
            if user_row:
                # Обновляем существующую строку
                self.service.spreadsheets().values().update(
                    spreadsheetId=self.spreadsheet_id,
                    range=f'{self.sheet_name}!A{user_row}:Z{user_row}',
                    valueInputOption='RAW',
                    body={'values': [row_data]}
                ).execute()
                logger.info(f"✅ Данные клиента {username or user_id} обновлены в Google Sheets (строка {user_row})")
            else:
                # Добавляем новую строку
                self.service.spreadsheets().values().append(
                    spreadsheetId=self.spreadsheet_id,
                    range=f'{self.sheet_name}!A:Z',
                    valueInputOption='RAW',
                    body={'values': [row_data]}
                ).execute()
                logger.info(f"✅ Новый клиент {username or user_id} добавлен в Google Sheets")
            
            return True
            
        except Exception as e:
            logger.warning(f"⚠️ Ошибка при сохранении в Google Sheets (данные сохранены локально): {e}")
            return True  # Возвращаем True потому что локальное сохранение успешно
    
    def _format_row_data(
        self, 
        user_id: int,
        username: str,
        user_data: Dict
    ) -> list:
        """Форматирование данных для строки таблицы"""
        
        def get_value(key, default=""):
            """Получить значение или пустую строку"""
            value = user_data.get(key)
            if value is None:
                return default
            if isinstance(value, bool):
                return "Да" if value else "Нет"
            return str(value)
        
        return [
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),  # Дата/Время
            str(user_id),                                   # User ID
            get_value("client_name"),                       # Имя
            get_value("phone"),                             # Телефон
            username or "",                                 # Username
            f"tg://user?id={user_id}",                     # Ссылка на профиль
            get_value("has_land"),                         # Наличие участка
            get_value("cadastral_number"),                 # Кадастровый номер
            get_value("land_type"),                        # ВРИ
            get_value("utilities"),                        # Коммуникации
            get_value("has_project"),                      # Наличие проекта
            get_value("area"),                             # Площадь
            get_value("bedrooms"),                         # Спальни
            get_value("kitchen_living"),                   # Кухня-гостиная
            get_value("bathrooms"),                        # Санузлы
            get_value("floors"),                           # Этажность
            get_value("wall_material"),                    # Материал стен
            get_value("wall_thickness"),                   # Толщина стен
            get_value("finance_source"),                   # Источник финансирования
            get_value("mortgage_approved"),                # Ипотека одобрена
            get_value("start_timeline"),                   # Срок начала
            get_value("needs_gpzu"),                       # Нужен ГПЗУ
            get_value("current_stage"),                    # Статус диалога
            get_value("objections"),                       # Возражения
            get_value("selected_package"),                 # Комплектация
            get_value("estimated_cost")                    # Стоимость
        ]
    
    def _save_locally(self, user_id: int, username: str, user_data: Dict):
        """Сохранение данных локально в файл как резерв"""
        try:
            import os
            import csv
            backup_dir = "/home/ubuntu/code_artifacts/archion_bot/leads_backup"
            os.makedirs(backup_dir, exist_ok=True)
            
            # Сохраняем в JSONL (полный формат)
            backup_file = f"{backup_dir}/leads.jsonl"
            backup_data = {
                "timestamp": datetime.now().isoformat(),
                "user_id": user_id,
                "username": username,
                "data": user_data
            }
            
            with open(backup_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(backup_data, ensure_ascii=False) + '\n')
            
            # Сохраняем в CSV (удобный для просмотра)
            csv_file = f"{backup_dir}/leads.csv"
            csv_exists = os.path.exists(csv_file)
            
            row_data = self._format_row_data(user_id, username, user_data)
            headers = [
                "Дата/Время", "User ID", "Имя", "Телефон", "Username", "Ссылка на профиль",
                "Наличие участка", "Кадастровый номер", "ВРИ", "Коммуникации",
                "Наличие проекта", "Площадь (м²)", "Спальни", "Кухня-гостиная",
                "Санузлы", "Этажность", "Материал стен", "Толщина стен",
                "Источник финансирования", "Ипотека одобрена", "Срок начала",
                "Нужен ГПЗУ", "Статус диалога", "Возражения", "Комплектация", "Стоимость"
            ]
            
            with open(csv_file, 'a', encoding='utf-8', newline='') as f:
                writer = csv.writer(f)
                if not csv_exists:
                    writer.writerow(headers)
                writer.writerow(row_data)
            
            logger.info(f"💾 Данные клиента {username or user_id} сохранены локально (JSONL + CSV)")
        except Exception as e:
            logger.error(f"Ошибка при локальном сохранении: {e}")
    
    def get_client_data(self, user_id: int) -> Optional[Dict]:
        """Получение данных клиента из таблицы"""
        if not self.service or not self.sheets_available:
            logger.debug("Google Sheets недоступен")
            return None
            
        try:
            # Ищем строку пользователя
            user_row = self._find_user_row(user_id)
            
            if user_row:
                # Читаем данные строки
                result = self.service.spreadsheets().values().get(
                    spreadsheetId=self.spreadsheet_id,
                    range=f'{self.sheet_name}!A{user_row}:Z{user_row}'
                ).execute()
                
                return result.get('values', [[]])[0]
            
            return None
            
        except Exception as e:
            logger.error(f"Ошибка при получении данных из Google Sheets: {e}")
            return None
