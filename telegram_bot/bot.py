class BotConfig:
        TOKEN = "7629626246:AAHjHLHKxnJ3PKjjNuNGLZnP3n9j87Gsh2s"
        CREATOR_CHAT_ID = 491811117

import telebot
from telebot.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton, \
        ReplyKeyboardRemove
import sqlite3

class Question:
        def __init__(self, question, correct, incorrect):
            self.question = question
            self.correct = correct
            self.incorrect = incorrect


class UserData:
        def __init__(self):
            self.name = None
            self.age = None
            self.direction = None
            self.level = None
            self.purpose = None
            self.field = None
            self.phone = None

    # --- ИСПРАВЛЕННЫЙ КЛАСС DATABASE ---
class Database:
    def __init__(self, db_name="school_data.db"):
        self.conn = sqlite3.connect(db_name, check_same_thread=False)
        self.create_table()

    def create_table(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                user_name TEXT,
                lessons_balance INTEGER DEFAULT 0
            )
        ''')
        self.conn.commit()

    def get_user_info(self, user_id):
        cursor = self.conn.cursor()
        cursor.execute('SELECT user_name, lessons_balance FROM users WHERE user_id = ?', (user_id,))
        return cursor.fetchone()

    # ВАЖНО: Проверьте наличие этого метода
    def add_lessons(self, user_id, name, amount):
        cursor = self.conn.cursor()
        info = self.get_user_info(user_id)
        current_balance = info[1] if info else 0
        new_balance = current_balance + amount

        cursor.execute('''
            INSERT OR REPLACE INTO users (user_id, user_name, lessons_balance) 
            VALUES (?, ?, ?)
        ''', (user_id, name, new_balance))
        self.conn.commit()
        return new_balance

    # ВАЖНО: Проверьте наличие этого метода
    def subtract_lessons(self, user_id, amount):
        cursor = self.conn.cursor()
        info = self.get_user_info(user_id)
        name = info[0] if info else "Учень"
        current_balance = info[1] if info else 0
        new_balance = max(0, current_balance - amount)

        cursor.execute('''
            INSERT OR REPLACE INTO users (user_id, user_name, lessons_balance) 
            VALUES (?, ?, ?)
        ''', (user_id, name, new_balance))
        self.conn.commit()
        return new_balance

    def get_balance(self, user_id):
        info = self.get_user_info(user_id)
        return info[1] if info else 0

db = Database()

class UserResponses:
        def __init__(self):
            self.score = 0
            self.current_question = 0



class BotHandlers:
        def __init__(self, bot):
            self.bot = bot

            self.user_responses = {}
            self.user_data = {}

            self.programming_languages = {
                "Основи програмування": ["Python", "JavaScript", "Java", "C#", "C++", "Swift", "Kotlin"],
                "Веб розробка": ["HTML/CSS", "JavaScript", "Python (Django/Flask)", "PHP", "TypeScript", "Ruby on Rails",
                                "Go"],
                "Розробка ігр": ["C# (Unity)", "C++", "Unreal Engine", "Godot", "Lua", "Swift (SpriteKit)", "Rust (Bevy)"],
                "Відеомонтаж": ["Adobe Premiere Pro", "CatpCut"],
                "Розробка телеграм ботів": ["Python (Telegram API)", "JavaScript (Node.js)", "PHP", "Go", "Ruby",
                                            "C# (Bot Framework)"]
            }

        def ask_user_age(self, message):
            user_data = UserData()
            user_data.name = message.text
            self.user_data[message.chat.id] = user_data

            direction_keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
            # Добавили Математику в ряд к остальным
            direction_keyboard.add(
                KeyboardButton("Англійська мова"),
                KeyboardButton("Програмування"),
                KeyboardButton("Математика")
            )
            direction_keyboard.add(KeyboardButton("🔙 Назад"))

            self.bot.send_message(message.chat.id, "Дякую! Оберіть напрямок:", reply_markup=direction_keyboard)

        # 2. Логика "развилки" — решаем, что спрашивать после выбора возраста
        def choose_age(self, message):
            if message.chat.id not in self.user_data:
                self.bot.send_message(message.chat.id, "Ваші дані не знайдено. Будь ласка, заповніть анкету знову.")
                return self.sign_up_for_trial_lesson(message)

            user_data = self.user_data[message.chat.id]
            user_data.age = message.text

            # ПУТЬ 1: Английский
            if user_data.direction == "Англійська мова":
                level_keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
                level_keyboard.add(KeyboardButton("Тільки починаю свій шлях"),
                                   KeyboardButton("Вже трошки розумію"),
                                   KeyboardButton("Майже риба у воді"))
                level_keyboard.add(KeyboardButton("🔙 Назад"))
                self.bot.send_message(message.chat.id, "Який у Вас рівень?", reply_markup=level_keyboard)

            # ПУТЬ 2: Твоя Математика (самый короткий путь)
            elif user_data.direction == "Математика":
                phone_keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
                phone_keyboard.add(KeyboardButton("📞 Поділитися номером телефона", request_contact=True))
                phone_keyboard.add(KeyboardButton("🔙 Назад"))
                self.bot.send_message(message.chat.id,
                                      "Дякую! Натисніть кнопку нижче, щоб залишити телефон для зв'язку щодо математики:",
                                      reply_markup=phone_keyboard)

            # ПУТЬ 3: Программирование
            else:
                field_keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
                field_keyboard.add(KeyboardButton("Основи програмування"), KeyboardButton("Веб розробка"),
                                   KeyboardButton("Розробка ігр"))
                field_keyboard.add(KeyboardButton("Відеомонтаж"), KeyboardButton("Розробка телеграм ботів"))
                field_keyboard.add(KeyboardButton("🔙 Назад"))
                self.bot.send_message(message.chat.id, "Який напрямок цікавить?", reply_markup=field_keyboard)

        # 3. Формирование сообщения для вас (админа)
        def format_application_message(self, user_data, user_id):
            header = f"🆔 **ID для бази:** `{user_id}`\n"

            name = getattr(user_data, 'name', 'Не вказано')
            age = getattr(user_data, 'age', 'Не вказано')
            phone = getattr(user_data, 'phone', 'Не вказано')
            direction = getattr(user_data, 'direction', 'Не вказано')

            if direction == "Англійська мова":
                level = getattr(user_data, 'level', 'Не вказано')
                purpose = getattr(user_data, 'purpose', 'Не вказано')
                content = (
                    "\n📝 **Нова заявка (Англійська):**\n\n"
                    f"👤 Ім'я: {name}\n"
                    f"👶 Вік: {age}\n"
                    f"📊 Рівень: {level}\n"
                    f"🎯 Ціль: {purpose}\n"
                    f"📞 Телефон: {phone}"
                )
            elif direction == "Математика":
                purpose = getattr(user_data, 'purpose', 'Не вказано')
                content = (
                    "\n📐 **Нова заявка (Математика):**\n\n"
                    f"👤 Ім'я: {name}\n"
                    f"👶 Вік: {age}\n"
                    f"🎯 Ціль: {purpose}\n"  # Теперь здесь будет "Підготовка до ЗНО" и т.д.
                    f"📞 Телефон: {phone}"
                )
            else:
                field = getattr(user_data, 'field', 'Не вказано')
                langs = ", ".join(user_data.selected_languages) if hasattr(user_data,
                                                                           'selected_languages') and user_data.selected_languages else "Не вказано"
                content = (
                    "\n💻 **Нова заявка (Програмування):**\n\n"
                    f"👤 Ім'я: {name}\n"
                    f"👶 Вік: {age}\n"
                    f"🧑‍💻 Сфера: {field}\n"
                    f"💻 Мови: {langs}\n"
                    f"📞 Телефон: {phone}"
                )

            return header + content

        def notify_creator(self, user_info, action):
            message = f"👤 Пользователь {user_info} выполнил действие: {action}"
            self.bot.send_message(BotConfig.CREATOR_CHAT_ID, message)

        def send_welcome(self, message):
            user_info = f"{message.from_user.first_name} {message.from_user.last_name} (@{message.from_user.username})"
            self.notify_creator(user_info, "запустил бота")

            self.bot.send_message(message.chat.id, "Heyyy💜\n\n"
                                                "Ми – онлайн-школа Glossaly, яка допоможе тобі освоїти сучасну англійську, "
                                                "що відкриває безмежні можливості та змінює життя!\n\n"
                                                "З нами ти вчитимеш мову на реальних прикладах, адже ми пояснюємо складне просто і доступно🔥\n\n"
                                                "Готуйся ламати стереотипи про навчання – разом із Glossaly ти почнеш вільно "
                                                "говорити англійською та станеш ще на крок ближче до свого bright future🤩\n\n"
                                                "Приєднуйся до нашої подорожі – виружаємо!")

            start_keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
            start_keyboard.add(KeyboardButton("Поїхали!"))

            self.bot.send_message(message.chat.id, "Натисни кнопку, щоб продовжити!", reply_markup=start_keyboard)

        def show_main_menu(self, message):
            user_info = f"{message.from_user.first_name} {message.from_user.last_name} (@{message.from_user.username})"
            self.notify_creator(user_info, "нажал 'Поїхали!'")

            main_menu = ReplyKeyboardMarkup(resize_keyboard=True)
            main_menu.add(
                KeyboardButton("✍ Записатись на пробний урок"), KeyboardButton("💰 Прайс та послуги")
            )
            main_menu.add(
                KeyboardButton("💳 Оплатити навчання"), KeyboardButton("❓ Часті запитання")
            )

            main_menu.add(
                KeyboardButton("🔙 Назад"), KeyboardButton("📞 Зв'язок з нами")
            )

            self.bot.send_message(message.chat.id, "Ось твоє головне меню! Вибери, що тебе цікавить:",
                                reply_markup=main_menu)

        def show_payment_menu(self, message):
            markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
            markup.add("ФОП", "Пейпал")
            markup.add("Перевірити стан оплати", "🔙 Назад")
            info = f"💳 **Ваш ID для оплати:** `{message.chat.id}`\n\nОберіть спосіб оплати:"
            self.bot.send_message(message.chat.id, info, reply_markup=markup, parse_mode="Markdown")

        def check_payment_status(self, message):
            balance = db.get_balance(message.chat.id)
            self.bot.send_message(message.chat.id, f"📚 Ваш баланс: **{balance}** занять.", parse_mode="Markdown")

        # Админ-панель (только для вас)
        def admin_panel_start(self, message):
            if message.chat.id != BotConfig.CREATOR_CHAT_ID: return
            msg = self.bot.send_message(message.chat.id, "👤 Введіть ID учня (цифри):")
            self.bot.register_next_step_handler(msg, self.admin_process_id)

        def admin_process_id(self, message):
            try:
                target_id = int(message.text)
                msg = self.bot.send_message(message.chat.id, f"📝 Введіть ім'я для учня {target_id}:")
                self.bot.register_next_step_handler(msg, self.admin_process_name, target_id)
            except:
                self.bot.send_message(message.chat.id, "❌ Помилка: ID має бути числовим.")

        def admin_process_name(self, message, target_id):
            user_name = message.text
            markup = ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
            markup.add(KeyboardButton("➕ Додати уроки"), KeyboardButton("➖ Списати уроки"))

            msg = self.bot.send_message(message.chat.id, f"Що зробити для {user_name}?", reply_markup=markup)
            self.bot.register_next_step_handler(msg, self.admin_choose_action, target_id, user_name)

        def admin_choose_action(self, message, target_id, user_name):
            action = message.text
            if action not in ["➕ Додати уроки", "➖ Списати уроки"]:
                self.bot.send_message(message.chat.id, "Будь ласка, оберіть дію на кнопках.")
                return

            # Здесь мы УДАЛЯЕМ клавиатуру (ReplyKeyboardRemove), чтобы вы писали число сами
            msg = self.bot.send_message(
                message.chat.id,
                f"Введите количество уроков для действия '{action}':\n(Просто напишите число цифрами)",
                reply_markup=ReplyKeyboardRemove()
            )
            self.bot.register_next_step_handler(msg, self.admin_finalize_payment, target_id, user_name, action)

        def admin_finalize_payment(self, message, target_id, user_name, action):
            try:
                # Бот берет число, которое вы написали вручную
                amount = int(message.text)

                if "Додати" in action:
                    new_bal = db.add_lessons(target_id, user_name, amount)
                    text_admin = f"✅ Додано {amount} занять для {user_name}."
                    text_user = f"🎉 {user_name}, оплата підтверджена! +{amount} занять.\n📚 Баланс: {new_bal}"
                else:
                    new_bal = db.subtract_lessons(target_id, amount)
                    text_admin = f"📖 Списано {amount} занять у {user_name}."
                    text_user = f"📖 {user_name}, проведено заняття: {amount}.\n📚 Залишок: {new_bal} занять."

                self.bot.send_message(message.chat.id, f"{text_admin}\nНовий баланс: {new_bal}")

                # Возвращаем обычное меню админу
                self.show_main_menu(message)

                # Уведомляем ученика
                self.bot.send_message(target_id, text_user)

                if new_bal == 1:
                    self.bot.send_message(target_id, "⚠️ **Увага!** Залишився останній оплачений урок.")

            except ValueError:
                # Если вы случайно ввели текст вместо цифр
                msg = self.bot.send_message(message.chat.id, "❌ Помилка: введіть число цифрами (наприклад: 5 или 10).")
                self.bot.register_next_step_handler(msg, self.admin_finalize_payment, target_id, user_name, action)


        def send_channel_link(self, message):
            user_info = f"{message.from_user.first_name} {message.from_user.last_name} (@{message.from_user.username})"
            self.notify_creator(user_info, "перешел в 'Канал з корисностями'")

            self.bot.send_message(message.chat.id,
                                "Доєднуйся та отримуй корисні поради та лайфхаки з вивчення англійської 👇\n\n👉 [Приєднатись](https://t.me/glossaly_lang)",
                                parse_mode="Markdown")

        def know_your_level(self, message):
            user_info = f"{message.from_user.first_name} {message.from_user.last_name} (@{message.from_user.username})"
            self.notify_creator(user_info, "захотел узнать свой уровень")

            confirm_keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
            confirm_keyboard.add(KeyboardButton("Так, хочу пройти тест"), KeyboardButton("Ні, повернутись до меню"))
            self.bot.send_message(message.chat.id, "Ви хочете пройти тест для визначення вашого рівня?",
                                reply_markup=confirm_keyboard)

        def go_back(self, message):
            user_info = f"{message.from_user.first_name} {message.from_user.last_name} (@{message.from_user.username})"
            self.notify_creator(user_info, "нажал 'Назад'")

            self.show_main_menu(message)

        def contact_manager(self, message):
            # Обробка даних користувача
            first_name = message.from_user.first_name or ""
            last_name = message.from_user.last_name or ""
            username = f"@{message.from_user.username}" if message.from_user.username else "немає юзернейму"

            user_info = f"{first_name} {last_name} ({username})".strip()
            self.notify_creator(user_info, "захотів зв'язатися з менеджером")

            contact_keyboard = InlineKeyboardMarkup()

            # Додаємо кожну кнопку окремим викликом .add(), щоб вони йшли вертикально
            contact_keyboard.add(InlineKeyboardButton("📸 Instagram", url="https://www.instagram.com/glossaly.lang/"))
            contact_keyboard.add(InlineKeyboardButton("🔵 Facebook", url="https://www.facebook.com/glossalyschool"))
            contact_keyboard.add(InlineKeyboardButton("🎵 TikTok", url="https://www.tiktok.com/@glossaly.lang"))

            # Кнопка "Назад" в самому низу
            contact_keyboard.add(InlineKeyboardButton("🔙 Назад", callback_data="go_back"))

            self.bot.send_message(
                message.chat.id,
                "Оберіть зручну соцмережу для зв'язку або поверніться назад:",
                reply_markup=contact_keyboard
            )

            telegram_keyboard = InlineKeyboardMarkup()
            telegram_keyboard.add(InlineKeyboardButton("💬 Написати в Telegram", url="https://t.me/Glossaly"))
            self.bot.send_message(
                message.chat.id,
                "Якщо ти маєш питання та не знайшов на нього відповідь у кнопці «❓ Часті запитання», "
                "то можеш написати менеджеру в Telegram 👇\n\n"
                "Або просто напиши своє запитання нижче прямо в боті 👇",
                reply_markup=telegram_keyboard
            )

        def sign_up_for_trial_lesson(self, message):
            user_info = f"{message.from_user.first_name} {message.from_user.last_name} (@{message.from_user.username})"
            self.notify_creator(user_info, "нажал 'Записатись на пробний урок'")

            # Отправляем сообщение с просьбой ввести имя и скрываем клавиатуру
            self.bot.send_message(message.chat.id, "Будь ласка, введіть ваше ім'я:", reply_markup=ReplyKeyboardRemove())
            self.bot.register_next_step_handler(message, self.ask_user_age)

        def ask_user_age(self, message):
            user_data = UserData()
            user_data.name = message.text
            self.user_data[message.chat.id] = user_data

            direction_keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
            # Первый ряд кнопок
            direction_keyboard.row(KeyboardButton("Англійська мова"), KeyboardButton("Програмування"))
            # ВТОРОЙ РЯД специально для Математики
            direction_keyboard.row(KeyboardButton("Математика"))
            # Третий ряд для кнопки назад
            direction_keyboard.row(KeyboardButton("🔙 Назад"))

            self.bot.send_message(message.chat.id, "Дякую! Оберіть напрямок:", reply_markup=direction_keyboard)

        def choose_direction(self, message):
            if message.chat.id not in self.user_data:
                self.bot.send_message(message.chat.id, "Упс! Схоже, сесія застаріла. Почнемо спочатку?")
                return self.sign_up_for_trial_lesson(message)

            user_data = self.user_data[message.chat.id]
            user_data.direction = message.text

            # Теперь бот спрашивает про возраст для ВСЕХ предметов одинаково
            age_keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
            age_keyboard.add(KeyboardButton("Для дитини"), KeyboardButton("Для дорослого"))
            age_keyboard.add(KeyboardButton("🔙 Назад"))

            self.bot.send_message(message.chat.id, f"Ви обрали {user_data.direction}. Для дитини чи дорослого?",
                                  reply_markup=age_keyboard)

        def choose_math_purpose(self, message):
            if message.chat.id not in self.user_data:
                return self.sign_up_for_trial_lesson(message)

            user_data = self.user_data[message.chat.id]

            if message.text == "🔙 Назад":
                return self.choose_direction(message)

            user_data.purpose = message.text  # Сохраняем цель (ЗНО, Школа и т.д.)

            phone_keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
            phone_keyboard.add(KeyboardButton("📞 Поділитися номером телефона", request_contact=True))
            phone_keyboard.add(KeyboardButton("🔙 Назад"))

            self.bot.send_message(message.chat.id,
                                  f"Дякую! Ви обрали: {user_data.purpose}.\nНатисніть кнопку нижче, щоб залишити номер для зв'язку:",
                                  reply_markup=phone_keyboard)
        def choose_age(self, message):
            if message.chat.id not in self.user_data:
                return self.sign_up_for_trial_lesson(message)

            user_data = self.user_data[message.chat.id]
            user_data.age = message.text

            if user_data.direction == "Англійська мова":
                level_keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
                level_keyboard.add(KeyboardButton("Тільки починаю свій шлях"),
                                   KeyboardButton("Вже трошки розумію"),
                                   KeyboardButton("Майже риба у воді"))
                level_keyboard.add(KeyboardButton("🔙 Назад"))
                self.bot.send_message(message.chat.id, "Який у Вас рівень?", reply_markup=level_keyboard)

            # НОВАЯ ЛОГИКА ТУТ:
            elif user_data.direction == "Математика":
                math_purpose_keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
                math_purpose_keyboard.add(KeyboardButton("Підтягнути шкільний рівень"))
                math_purpose_keyboard.add(KeyboardButton("Підготовка до ЗНО/НМТ"))
                math_purpose_keyboard.add(KeyboardButton("Допомога по університету"))
                math_purpose_keyboard.add(KeyboardButton("🔙 Назад"))

                self.bot.send_message(message.chat.id, "Яка ваша основна мета вивчення математики?",
                                      reply_markup=math_purpose_keyboard)
                # Регистрируем следующий шаг
                self.bot.register_next_step_handler(message, self.choose_math_purpose)

            elif user_data.direction == "Програмування":
                field_keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
                field_keyboard.add(KeyboardButton("Основи програмування"), KeyboardButton("Веб розробка"),
                                   KeyboardButton("Розробка ігр"))
                field_keyboard.add(KeyboardButton("Відеомонтаж"), KeyboardButton("Розробка телеграм ботів"))
                field_keyboard.add(KeyboardButton("🔙 Назад"))
                self.bot.send_message(message.chat.id, "Який напрямок цікавить?", reply_markup=field_keyboard)

        def choose_english_level(self, message):
            if message.chat.id not in self.user_data:
                return self.sign_up_for_trial_lesson(message)

            user_data = self.user_data[message.chat.id]
            user_data.level = message.text

            purpose_keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
            purpose_keyboard.add(KeyboardButton("Підвищення рівня"), KeyboardButton("Підготовка до іспитів"),
                                KeyboardButton("Розмовна практика"))
            purpose_keyboard.add(KeyboardButton("🔙 Назад"))

            self.bot.send_message(message.chat.id, "Яка Ваша ціль?", reply_markup=purpose_keyboard)

        def choose_english_purpose(self, message):
            user_data = self.user_data[message.chat.id]
            user_data.purpose = message.text

            phone_keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
            phone_keyboard.add(KeyboardButton("📞 Поділитися номером телефона", request_contact=True))
            phone_keyboard.add(KeyboardButton("🔙 Назад"))

            self.bot.send_message(message.chat.id, "Дякую! Натисніть кнопку нижче, щоб поділитися вашим номером телефона:",
                                reply_markup=phone_keyboard)

        def choose_programming_field(self, message):
            user_data = self.user_data[message.chat.id]
            user_data.field = message.text

            if not hasattr(user_data, "selected_languages"):
                user_data.selected_languages = []

            self.show_language_selection(message)

        def show_language_selection(self, message):
            user_data = self.user_data[message.chat.id]
            selected = ", ".join(
                user_data.selected_languages) if user_data.selected_languages else "Поки що нічого не вибрано"

            languages = self.programming_languages.get(user_data.field, [])

            languages_keyboard = ReplyKeyboardMarkup(resize_keyboard=True, row_width=3)

            for i in range(0, len(languages), 3):
                row = languages[i:i + 3]
                languages_keyboard.add(*[KeyboardButton(lang) for lang in row])

            languages_keyboard.add(KeyboardButton("✅ Готово"), KeyboardButton("🔙 Назад"))

            self.bot.send_message(
                message.chat.id,
                f"🔹 **Напрямок:** {user_data.field}\n"
                f"🔸 **Обрані мови:** {selected}\n\n"
                "Оберіть мови програмування, які вас цікавлять:",
                reply_markup=languages_keyboard,
                parse_mode="Markdown"
            )
            self.bot.register_next_step_handler(message, self.handle_language_selection)
        def handle_language_selection(self, message):
            user_data = self.user_data[message.chat.id]

            if message.text == "✅ Готово":
                if not user_data.selected_languages:
                    self.bot.send_message(message.chat.id, "Ви не обрали жодної мови. Будь ласка, оберіть хоча б одну.")
                    self.show_language_selection(message)
                else:
                    self.ask_for_phone(message)

            elif message.text == "🔙 Назад":
                self.choose_programming_field(message)

            else:
                if message.text in self.programming_languages.get(user_data.field,
                                                                []) and message.text not in user_data.selected_languages:
                    user_data.selected_languages.append(message.text)
                elif message.text in user_data.selected_languages:
                    user_data.selected_languages.remove(message.text)
                self.show_language_selection(message)
        def ask_for_phone(self, message):
            user_data = self.user_data[message.chat.id]

            selected_languages = ", ".join(user_data.selected_languages)
            self.bot.send_message(message.chat.id, f"Ви обрали такі мови програмування: {selected_languages}")

            phone_keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
            phone_keyboard.add(KeyboardButton("📞 Поділитися номером телефона", request_contact=True))
            phone_keyboard.add(KeyboardButton("🔙 Назад"))

            self.bot.send_message(message.chat.id, "Дякую! Натисніть кнопку нижче, щоб поділитися вашим номером телефона:",
                                reply_markup=phone_keyboard)

        def faq_menu(self, message):
            faq_keyboard = ReplyKeyboardMarkup(resize_keyboard=True, row_width=1)
            faq_keyboard.add(
                KeyboardButton("1. Де проходять онлайн-заняття?"),
                KeyboardButton("2. Як приєднатися до заняття?"),
                KeyboardButton("3. Що потрібно для онлайн-уроку?"),
                KeyboardButton("4. Чи є домашнє завдання?"),
                KeyboardButton("5. За яким підручником працюємо?"),
                KeyboardButton("6. Як здійснюється оплата?"),
                KeyboardButton("7. Скільки триває урок?"),
                KeyboardButton("8. Що робити, якщо у мене велика різниця в часі?"),
                KeyboardButton("9. З чого мені краще почати?"),
                KeyboardButton("10. Чи є у вас пробний урок?"),
                KeyboardButton("🔙 Назад")
            )

            self.bot.send_message(message.chat.id, "Оберіть питання, яке вас цікавить:", reply_markup=faq_keyboard)

        def faq_1(self, message):
            answer = (
                "📌 1. Де проходять онлайн-заняття?\n\n"
                "Наші заняття проходять у Zoom та Google Meet. Перед кожним уроком ви отримаєте зручне посилання для підключення, "
                "тож все, що вам потрібно — це просто натиснути на нього й приєднатися. 😊"
            )
            self.bot.send_message(message.chat.id, answer)

        def faq_2(self, message):
            answer = (
                "📌 2. Як приєднатися до заняття?\n\n"
                "🔹 Zoom: Натисніть на посилання від викладача та виберіть 'Join Meeting'. Якщо система запитає, введіть ідентифікатор конференції та пароль.\n"
                "🔹 Google Meet: Відкрийте надіслане посилання, увійдіть у свій Google-акаунт (якщо потрібно) та натисніть 'Приєднатися'."
            )
            self.bot.send_message(message.chat.id, answer)

        def faq_3(self, message):
            answer = (
                "📌 3. Що потрібно для онлайн-уроку?\n\n"
                "Щоб уроки були комфортними та продуктивними, вам знадобиться:\n"
                "✔ Комп’ютер, планшет або смартфон.\n"
                "✔ Стабільний інтернет.\n"
                "✔ Навушники та мікрофон для якісного зв’язку.\n"
                "✔ Блокнот і ручка для нотаток.\n"
                "Головне — це гарний настрій та бажання вчитися! 😍"
            )
            self.bot.send_message(message.chat.id, answer)

        def faq_4(self, message):
            answer = (
                "📌 4. Чи є домашнє завдання?\n\n"
                "Так, ми радимо виконувати домашні завдання, оскільки вони допомагають краще закріпити матеріал і досягти швидших результатів. "
                "Однак, якщо у вас щільний графік або багато інших справ, ми можемо адаптувати навчання так, щоб вам було комфортно навіть без домашніх завдань. "
                "Головне — щоб навчання приносило вам радість! 😊"
            )
            self.bot.send_message(message.chat.id, answer)

        def faq_5(self, message):
            answer = (
                "📌 5. За яким підручником працюємо?\n\n"
                "Ми використовуємо сучасні підручники Оксфордського зразка, але головний акцент робимо на індивідуальний підхід. "
                "Ваш викладач підбере матеріали відповідно до ваших цілей, рівня та інтересів, щоб навчання було максимально ефективним і захопливим. 📚"
            )
            self.bot.send_message(message.chat.id, answer)

        def faq_6(self, message):
            answer = (
                "📌 6. Як здійснюється оплата?\n\n"
                "Ми пропонуємо зручні варіанти оплати, щоб вам було комфортно:\n"
                "💰 Можна сплачувати за тиждень або за місяць — обирайте, як вам зручніше!\n"
                "Якщо у вас є будь-які питання щодо оплати, просто повідомте нас, і ми знайдемо найкращий варіант для вас. 😊"
            )
            self.bot.send_message(message.chat.id, answer)

        def faq_7(self, message):
            answer = (
                "📌 7. Скільки триває урок?\n\n"
                "Один урок триває 55-60 хвилин. Якщо раптом через форс-мажор урок закінчиться раніше, то ми обов’язково допрацюємо цей час на наступному занятті, "
                "щоб у вас не було прогалин у матеріалі."
            )
            self.bot.send_message(message.chat.id, answer)

        def faq_8(self, message):
            answer = (
                "📌 8. Що робити, якщо у мене велика різниця в часі?\n\n"
                "Не хвилюйтеся! Ми дуже гнучкі у виборі розкладу та підлаштуємося під ваш час. Навіть якщо ви перебуваєте в іншому часовому поясі, "
                "ми знайдемо зручний час для занять, адже працюємо 24/7! 🕰"
            )
            self.bot.send_message(message.chat.id, answer)

        def faq_9(self, message):
            answer = (
                "📌 9. З чого мені краще почати?\n\n"
                "Найкращий старт — це пробний урок. Він допоможе вам познайомитися з викладачем, а також визначити ваш рівень та навчальні потреби. "
                "Так ми зможемо побудувати програму навчання спеціально для вас. 😊"
            )
            self.bot.send_message(message.chat.id, answer)

        def faq_10(self, message):
            answer = (
                "📌 10. Чи є у вас пробний урок?\n\n"
                "Так, і він повністю безкоштовний! Це чудова можливість познайомитися, обговорити ваші цілі та зрозуміти, як проходитиме навчання. "
                "Ми хочемо, щоб ви відчували себе комфортно та впевнено з першого заняття! 🌟\n\n"
                "Якщо у вас залишилися запитання, ми завжди на зв’язку. Чекаємо на вас на уроці! 💖"
            )

            # Создаем клавиатуру с кнопкой для записи на пробный урок
            sign_up_keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
            sign_up_keyboard.add(KeyboardButton("✍ Записатись на пробний урок"))
            sign_up_keyboard.add(KeyboardButton("🔙 Назад"))

            # Отправляем сообщение с ответом и клавиатурой
            self.bot.send_message(message.chat.id, answer, reply_markup=sign_up_keyboard)

        def handle_contact(self, message):
            user_id = message.chat.id

            if user_id not in self.user_data:
                self.bot.send_message(user_id, "Ой, сесія застаріла. Будь ласка, почніть заповнення заявки знову.")
                return

            user_data = self.user_data[user_id]
            user_data.phone = message.contact.phone_number

            # Отправляем подтверждение пользователю
            self.bot.send_message(user_id, "Дякуємо! Ваша заявка прийнята. Менеджер зв’яжеться з Вами найближчим часом.")

            # Вызываем отправку админу
            self.send_application_to_creator(user_data, user_id)

            # Очищаем временные данные
            del self.user_data[user_id]

        def send_application_to_creator(self, user_data, user_id):
            application_message = self.format_application_message(user_data, user_id)
            self.bot.send_message(BotConfig.CREATOR_CHAT_ID, application_message, parse_mode="Markdown")

        def go_back_callback(self, call):
            self.show_main_menu(call.message)


if __name__ == "__main__":
    bot = telebot.TeleBot(BotConfig.TOKEN)
    handlers = BotHandlers(bot)

    @bot.message_handler(commands=['admin'])
    def handle_admin(message):
        handlers.admin_panel_start(message)

    @bot.message_handler(func=lambda message: message.text == "💳 Оплатити навчання")
    def handle_payment(message):
        user_info = f"{message.from_user.first_name} (@{message.from_user.username})"
        handlers.notify_creator(user_info, "натиснув 'Оплатити навчання'")
        handlers.show_payment_menu(message)

    @bot.message_handler(func=lambda message: message.text in ["ФОП", "Пейпал"])
    def handle_payment_method(message):
        if message.text == "ФОП":
            bot.send_message(message.chat.id,
                             "Отримувач: ФОП Помазан Віктор Вікторович\n"
                             "🔹 IBAN: `UA223515330000026009035909497`\n\n"
                             "Надішліть чек менеджеру @Glossaly.", parse_mode="Markdown")
        elif message.text == "Пейпал":
            bot.send_message(message.chat.id,
                             "PayPal: `teacher.vitya@gmail.com`\n\n"
                             "Надішліть скріншот менеджеру @Glossaly.", parse_mode="Markdown")

    @bot.message_handler(func=lambda message: message.text == "Перевірити стан оплати")
    def handle_check_status(message):
        handlers.check_payment_status(message)


    @bot.message_handler(commands=['start'])
    def handle_start(message):
        user_info = f"{message.from_user.first_name} (@{message.from_user.username})"
        handlers.notify_creator(user_info, "запустив бота")

        welcome = "Heyyy💜\nМи – онлайн-школа Glossaly! Разом ми почнемо вільно говорити англійською🤩"
        bot.send_message(message.chat.id, welcome)
        handlers.show_main_menu(message)

    @bot.message_handler(func=lambda message: message.text == "Ні, повернутись до меню")
    def handle_cancel_test_confirmation(message):
        handlers.show_main_menu(message)

    @bot.message_handler(func=lambda message: message.text == "🔙 Назад")
    def handle_go_back(message):
        handlers.go_back(message)

    @bot.message_handler(func=lambda message: message.text == "📞 Зв'язок з нами")
    def handle_contact_manager(message):
        handlers.contact_manager(message)

    @bot.message_handler(func=lambda message: message.text == "✍ Записатись на пробний урок")
    def handle_sign_up_for_trial_lesson(message):
        handlers.sign_up_for_trial_lesson(message)


    # Было: message.text in ["Англійська мова", "Програмування"]
    # Нужно сделать так:
    @bot.message_handler(func=lambda message: message.text in ["Англійська мова", "Програмування", "Математика"])
    def handle_direction_choice(message):
        handlers.choose_direction(message)

    @bot.message_handler(func=lambda message: message.text in ["Для дитини", "Для дорослого"])
    def handle_choose_age(message):
        handlers.choose_age(message)

    @bot.message_handler(func=lambda message: message.text in ["Тільки починаю свій шлях", "Вже трошки розумію", "Майже риба у воді"])
    def handle_choose_english_level(message):
        handlers.choose_english_level(message)

    @bot.message_handler(func=lambda message: message.text in ["Підвищення рівня", "Підготовка до іспитів", "Розмовна практика"])
    def handle_choose_english_purpose(message):
        handlers.choose_english_purpose(message)

    @bot.message_handler(func=lambda message: message.text in ["Основи програмування", "Веб розробка", "Розробка ігр", "Відеомонтаж", "Розробка телеграм ботів"])
    def handle_choose_programming_field(message):
        handlers.choose_programming_field(message)

    @bot.message_handler(func=lambda message: message.text == "❓ Часті запитання")
    def handle_faq_menu(message):
        handlers.faq_menu(message)

    # Групповой обработчик для FAQ (чтобы не дублировать код для каждого вопроса)
    @bot.message_handler(func=lambda message: message.text.startswith(("1.", "2.", "3.", "4.", "5.", "6.", "7.", "8.", "9.", "10.")))
    def handle_faqs(message):
        if "1." in message.text: handlers.faq_1(message)
        elif "2." in message.text: handlers.faq_2(message)
        elif "3." in message.text: handlers.faq_3(message)
        elif "4." in message.text: handlers.faq_4(message)
        elif "5." in message.text: handlers.faq_5(message)
        elif "6." in message.text: handlers.faq_6(message)
        elif "7." in message.text: handlers.faq_7(message)
        elif "8." in message.text: handlers.faq_8(message)
        elif "9." in message.text: handlers.faq_9(message)
        elif "10." in message.text: handlers.faq_10(message)

    @bot.message_handler(func=lambda message: message.text == "💰 Прайс та послуги")
    def handle_price_and_services(message):
        user_info = f"{message.from_user.first_name} {message.from_user.last_name} (@{message.from_user.username})"
        handlers.notify_creator(user_info, "нажал '💰 Прайс та послуги'")
        bot.send_message(message.chat.id, "Вибачте, цей розділ на етапі розробки. Ми повідомимо Вас як тільки відремонтуємо його, дякую :3")

    @bot.message_handler(content_types=['contact'])
    def handle_contact(message):
        handlers.handle_contact(message)

    @bot.callback_query_handler(func=lambda call: call.data == "go_back")
    def handle_go_back_callback(call):
        handlers.go_back_callback(call)

    print("Glossaly Bot is running...")
    bot.polling(none_stop=True)