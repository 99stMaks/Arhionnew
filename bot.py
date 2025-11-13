
"""
Основной модуль Telegram бота для Архион строй
"""

import logging
import asyncio
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes
)

from config import TELEGRAM_TOKEN, PACKAGES_PHOTO, COMPANY_INFO
from gemini_handler import GeminiHandler
from sheets_handler import SheetsHandler
from state_manager import StateManager

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Инициализация компонентов
gemini_handler = GeminiHandler()
sheets_handler = SheetsHandler()
state_manager = StateManager()

class ArchionBot:
    def __init__(self):
        """Инициализация бота"""
        self.gemini = gemini_handler
        self.sheets = sheets_handler
        self.state = state_manager
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /start"""
        user = update.effective_user
        user_id = user.id
        
        logger.info(f"Пользователь {user.username or user.id} начал диалог")
        
        # Сброс состояния при новом старте
        self.state.reset_user_state(user_id)
        
        # Приветственное сообщение через Gemini
        welcome_message = "Привет! Я новый клиент, хочу узнать о строительстве дома."
        
        # Генерируем ответ
        response, extracted_data = self.gemini.generate_response(
            user_message=welcome_message,
            conversation_history=[],
            current_stage=self.state.get_current_stage(user_id),
            user_data=self.state.get_user_data(user_id)
        )
        
        # Сохраняем в историю
        self.state.add_message(user_id, "user", "/start")
        self.state.add_message(user_id, "assistant", response)
        
        # Отправляем ответ
        await update.message.reply_text(response)
        
        # Сохраняем данные в Google Sheets
        if extracted_data:
            self.state.update_user_data(user_id, extracted_data)
        
        # Получаем данные пользователя и добавляем текущий этап
        final_user_data = self.state.get_user_data(user_id)
        final_user_data['current_stage'] = self.state.get_current_stage(user_id)
        
        self.sheets.save_client_data(
            user_id=user_id,
            username=user.username or "",
            user_data=final_user_data
        )
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка текстовых сообщений"""
        user = update.effective_user
        user_id = user.id
        message_text = update.message.text
        
        logger.info(f"Сообщение от {user.username or user.id}: {message_text}")
        
        # Получаем текущее состояние
        current_stage = self.state.get_current_stage(user_id)
        conversation_history = self.state.get_conversation_history(user_id)
        user_data = self.state.get_user_data(user_id)
        
        # Генерируем ответ через Gemini
        response, extracted_data = self.gemini.generate_response(
            user_message=message_text,
            conversation_history=conversation_history,
            current_stage=current_stage,
            user_data=user_data
        )
        
        # Сохраняем в историю
        self.state.add_message(user_id, "user", message_text)
        self.state.add_message(user_id, "assistant", response)
        
        # Обновляем данные пользователя
        if extracted_data:
            self.state.update_user_data(user_id, extracted_data)
            
            # Автоматически переходим к следующему этапу если нужно
            self._check_stage_completion(user_id, extracted_data)
        
        # Отправляем ответ
        await update.message.reply_text(response)
        
        # Отправляем фото комплектаций если обсуждаем расчет
        if current_stage == "CALCULATION" and "комплектаци" in response.lower():
            try:
                with open(PACKAGES_PHOTO, 'rb') as photo:
                    await update.message.reply_photo(
                        photo=photo,
                        caption="📋 Вот наглядная схема всех комплектаций"
                    )
            except Exception as e:
                logger.error(f"Ошибка при отправке фото: {e}")
        
        # Получаем обновленные данные пользователя и добавляем текущий этап
        final_user_data = self.state.get_user_data(user_id)
        final_user_data['current_stage'] = self.state.get_current_stage(user_id)
        
        # Сохраняем в Google Sheets
        self.sheets.save_client_data(
            user_id=user_id,
            username=user.username or "",
            user_data=final_user_data
        )
        
        # Логируем прогресс
        completion = self.state.get_completion_percentage(user_id)
        logger.info(f"Прогресс для {user.username or user.id}: {completion:.1f}% | Этап: {current_stage}")
    
    def _check_stage_completion(self, user_id: int, extracted_data: dict):
        """Проверка завершения текущего этапа и переход к следующему"""
        current_stage = self.state.get_current_stage(user_id)
        user_data = self.state.get_user_data(user_id)
        
        # Логика определения готовности к следующему этапу
        stage_complete = False
        
        if current_stage == "GREETING" and user_data.get("client_name"):
            stage_complete = True
        
        elif current_stage == "LAND_INQUIRY" and user_data.get("has_land") is not None:
            stage_complete = True
        
        elif current_stage == "PROJECT_INQUIRY" and user_data.get("has_project") is not None:
            stage_complete = True
        
        elif current_stage == "CONSTRUCTION_TYPE" and user_data.get("wall_material"):
            stage_complete = True
        
        elif current_stage == "FINANCE" and user_data.get("finance_source"):
            stage_complete = True
        
        elif current_stage == "TIMELINE" and user_data.get("start_timeline"):
            stage_complete = True
        
        elif current_stage == "CALCULATION" and user_data.get("selected_package"):
            stage_complete = True
        
        elif current_stage == "OBJECTIONS":
            # Этап возражений проходим после обсуждения
            stage_complete = True
        
        elif current_stage == "CONTACT_INFO" and user_data.get("phone"):
            stage_complete = True
        
        # Если этап завершен - переходим к следующему
        if stage_complete:
            new_stage = self.state.move_to_next_stage(user_id)
            logger.info(f"Переход к этапу: {new_stage}")
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /help"""
        help_text = f"""
🏡 *Архион строй - Строительство домов под ключ*

Я помогу вам с выбором комплектации и расчетом стоимости строительства дома в Крыму.

*Наши комплектации:*
• СТАНДАРТ (60 дней) - 40-42 тыс/м²
• КОНТУР (80 дней) - 62-68 тыс/м²
• ОСНОВА (120 дней) - 70-74 тыс/м²

*Контакты:*
📞 Телефон: {COMPANY_INFO['phone']}
⏱ Опыт: {COMPANY_INFO['experience']}
🏗 Построено: {COMPANY_INFO['projects']}

Напишите мне сообщение, и мы обсудим ваш проект!
        """
        await update.message.reply_text(help_text, parse_mode='Markdown')
    
    async def reset_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Сброс диалога"""
        user_id = update.effective_user.id
        self.state.reset_user_state(user_id)
        await update.message.reply_text(
            "🔄 Диалог сброшен. Начнем сначала! Напишите /start для начала."
        )
    
    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка ошибок"""
        logger.error(f"Ошибка при обработке обновления: {context.error}")
        
        if update and update.effective_message:
            await update.effective_message.reply_text(
                "😔 Извините, произошла ошибка. Попробуйте еще раз или напишите /reset для сброса диалога."
            )

def main():
    """Запуск бота"""
    logger.info("🚀 Запуск Архион строй бота...")
    
    # Создаем экземпляр бота
    bot = ArchionBot()
    
    # Создаем приложение
    application = Application.builder().token(TELEGRAM_TOKEN).build()
    
    # Регистрируем обработчики
    application.add_handler(CommandHandler("start", bot.start_command))
    application.add_handler(CommandHandler("help", bot.help_command))
    application.add_handler(CommandHandler("reset", bot.reset_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, bot.handle_message))
    
    # Обработчик ошибок
    application.add_error_handler(bot.error_handler)
    
    # Запускаем бота
    logger.info("✅ Бот запущен и готов к работе!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
