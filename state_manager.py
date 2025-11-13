
"""
Модуль для управления состоянием диалогов
"""

import json
from typing import Dict, Optional, List
from datetime import datetime
from config import CONVERSATION_STAGES

class StateManager:
    def __init__(self):
        """Инициализация хранилища состояний"""
        # Хранение состояний в памяти (для production лучше использовать Redis или БД)
        self.user_states: Dict[int, Dict] = {}
    
    def get_user_state(self, user_id: int) -> Dict:
        """
        Получить состояние пользователя
        
        Args:
            user_id: Telegram user ID
        
        Returns:
            Dict: состояние пользователя
        """
        if user_id not in self.user_states:
            self.user_states[user_id] = self._create_new_state()
        
        return self.user_states[user_id]
    
    def _create_new_state(self) -> Dict:
        """Создание нового состояния для пользователя"""
        return {
            "current_stage": CONVERSATION_STAGES[0],  # GREETING
            "stage_index": 0,
            "conversation_history": [],
            "user_data": {
                "client_name": None,
                "phone": None,
                "has_land": None,
                "cadastral_number": None,
                "land_type": None,
                "utilities": None,
                "has_project": None,
                "area": None,
                "bedrooms": None,
                "kitchen_living": None,
                "bathrooms": None,
                "floors": None,
                "wall_material": None,
                "wall_thickness": None,
                "finance_source": None,
                "mortgage_approved": None,
                "start_timeline": None,
                "needs_gpzu": None,
                "objections": None,
                "selected_package": None,
                "estimated_cost": None
            },
            "started_at": datetime.now().isoformat(),
            "last_activity": datetime.now().isoformat()
        }
    
    def update_user_data(self, user_id: int, data: Dict):
        """
        Обновление данных пользователя
        
        Args:
            user_id: Telegram user ID
            data: Новые данные для обновления
        """
        state = self.get_user_state(user_id)
        
        # Обновляем данные
        for key, value in data.items():
            if key in state["user_data"] and value is not None:
                state["user_data"][key] = value
        
        # Обновляем время последней активности
        state["last_activity"] = datetime.now().isoformat()
        
        # Обновляем текущий этап если он указан
        if "current_stage" in data:
            new_stage = data["current_stage"]
            if new_stage in CONVERSATION_STAGES:
                state["current_stage"] = new_stage
                state["stage_index"] = CONVERSATION_STAGES.index(new_stage)
    
    def add_message(
        self, 
        user_id: int, 
        role: str, 
        content: str
    ):
        """
        Добавление сообщения в историю диалога
        
        Args:
            user_id: Telegram user ID
            role: Роль отправителя (user/assistant)
            content: Текст сообщения
        """
        state = self.get_user_state(user_id)
        
        state["conversation_history"].append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
        
        # Ограничиваем историю последними 50 сообщениями
        if len(state["conversation_history"]) > 50:
            state["conversation_history"] = state["conversation_history"][-50:]
        
        state["last_activity"] = datetime.now().isoformat()
    
    def get_conversation_history(self, user_id: int) -> List[Dict]:
        """Получить историю диалога"""
        state = self.get_user_state(user_id)
        return state["conversation_history"]
    
    def get_current_stage(self, user_id: int) -> str:
        """Получить текущий этап диалога"""
        state = self.get_user_state(user_id)
        return state["current_stage"]
    
    def move_to_next_stage(self, user_id: int) -> str:
        """
        Переход к следующему этапу диалога
        
        Returns:
            str: Новый этап диалога
        """
        state = self.get_user_state(user_id)
        current_index = state["stage_index"]
        
        if current_index < len(CONVERSATION_STAGES) - 1:
            state["stage_index"] = current_index + 1
            state["current_stage"] = CONVERSATION_STAGES[current_index + 1]
        
        return state["current_stage"]
    
    def reset_user_state(self, user_id: int):
        """Сброс состояния пользователя"""
        self.user_states[user_id] = self._create_new_state()
    
    def get_user_data(self, user_id: int) -> Dict:
        """Получить собранные данные о пользователе"""
        state = self.get_user_state(user_id)
        return state["user_data"]
    
    def export_state(self, user_id: int) -> str:
        """Экспорт состояния в JSON"""
        state = self.get_user_state(user_id)
        return json.dumps(state, ensure_ascii=False, indent=2)
    
    def get_completion_percentage(self, user_id: int) -> float:
        """
        Получить процент заполненности данных
        
        Returns:
            float: Процент заполненности (0-100)
        """
        state = self.get_user_state(user_id)
        user_data = state["user_data"]
        
        # Считаем заполненные поля
        total_fields = len(user_data)
        filled_fields = sum(1 for value in user_data.values() if value is not None)
        
        return (filled_fields / total_fields) * 100 if total_fields > 0 else 0
