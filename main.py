import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from database import get_conn, create_table
from environs import Env

env = Env()
env.read_env()

bot = Bot(token=env.str("TOKEN"))
dp = Dispatcher()

create_table()

main_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="➕ Vazifa qo‘shish")],
        [KeyboardButton(text="📋 Vazifalarim")],
        [KeyboardButton(text="✏️ Vazifani o‘zgartirish"), KeyboardButton(text="🗑 Vazifani o‘chirish")]
    ],
    resize_keyboard=True
)

@dp.message(Command("start"))
async def start_handler(message: types.Message):
    await message.answer("Salom 👋\nQuyidagi tugmalar orqali vazifalarni boshqarishingiz mumkin:", reply_markup=main_keyboard)

@dp.message(lambda message: message.text == "➕ Vazifa qo‘shish")
async def add_task(message: types.Message):
    await message.answer("✍️ Vazifani kiriting:")

    @dp.message()
    async def save_task(msg: types.Message):
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("INSERT INTO tasks (user_id, task) VALUES (%s, %s)", (msg.from_user.id, msg.text))
        conn.commit()
        cur.close()
        conn.close()
        await msg.answer("✅ Vazifa saqlandi!", reply_markup=main_keyboard)
        dp.message.handlers.pop()

@dp.message(lambda message: message.text == "📋 Vazifalarim")
async def my_tasks(message: types.Message):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, task FROM tasks WHERE user_id = %s ORDER BY id", (message.from_user.id,))
    rows = cur.fetchall()
    cur.close()
    conn.close()

    if not rows:
        await message.answer("😐 Sizda vazifa yo‘q.", reply_markup=main_keyboard)
    else:
        text = "\n".join([f"{r[0]}. {r[1]}" for r in rows])
        await message.answer(f"📋 Sizning vazifalaringiz:\n{text}", reply_markup=main_keyboard)

@dp.message(lambda message: message.text == "🗑 Vazifani o‘chirish")
async def delete_task(message: types.Message):
    await message.answer("🗑 O‘chirmoqchi bo‘lgan vazifa ID raqamini kiriting:")

    @dp.message()
    async def delete_id(msg: types.Message):
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("DELETE FROM tasks WHERE id = %s AND user_id = %s", (msg.text, msg.from_user.id))
        conn.commit()
        if cur.rowcount == 0:
            await msg.answer("❌ Bunday ID sizda yo‘q.")
        else:
            await msg.answer("✅ Vazifa o‘chirildi.", reply_markup=main_keyboard)
        cur.close()
        conn.close()
        dp.message.handlers.pop()

@dp.message(lambda message: message.text == "✏️ Vazifani o‘zgartirish")
async def edit_task(message: types.Message):
    await message.answer("📝 O‘zgartirmoqchi bo‘lgan vazifa ID raqamini kiriting:")

    @dp.message()
    async def ask_id(msg: types.Message):
        task_id = msg.text
        await msg.answer("✏️ Yangi vazifa matnini kiriting:")

        @dp.message()
        async def new_text(m: types.Message):
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("UPDATE tasks SET task = %s WHERE id = %s AND user_id = %s",
                        (m.text, task_id, m.from_user.id))
            conn.commit()
            if cur.rowcount == 0:
                await m.answer("❌ Bunday ID sizda yo‘q.")
            else:
                await m.answer("✅ Vazifa o‘zgartirildi.", reply_markup=main_keyboard)
            cur.close()
            conn.close()
            dp.message.handlers.pop()
        dp.message.handlers.pop()

async def main():
    print("🤖 Bot ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
