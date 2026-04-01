from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
import os
import urllib.parse

from app.data.bmw_db import get_series_list, get_models_by_series

router = Router()
IMAGE_PATH = "app/images/"


def encode(text):
    return urllib.parse.quote(str(text), safe='')


def decode(text):
    return urllib.parse.unquote(text)


def main_menu():
    builder = InlineKeyboardBuilder()
    builder.button(text="Модели BMW", callback_data="models")
    builder.button(text="О боте", callback_data="about")
    builder.adjust(1)
    return builder.as_markup()


def series_menu():
    builder = InlineKeyboardBuilder()
    for series in get_series_list():
        encoded = encode(series)
        builder.button(text=series, callback_data=f"ser_{encoded}")
    builder.button(text="Главное меню", callback_data="main")
    builder.adjust(2)
    return builder.as_markup()


def models_menu(series):
    builder = InlineKeyboardBuilder()
    models = get_models_by_series(series)
    for model in models:
        encoded_series = encode(series)
        encoded_name = encode(model["name"])
        builder.button(text=model["name"], callback_data=f"mod_{encoded_series}|{encoded_name}")
    builder.button(text="Назад к сериям", callback_data="models")
    builder.button(text="Главное меню", callback_data="main")
    builder.adjust(2, 1, 1)
    return builder.as_markup()


def find_model(series, model_name):
    models = get_models_by_series(series)
    for model in models:
        if model["name"] == model_name:
            return model
    return None


@router.message(Command("start"))
async def start(message: Message):
    await message.answer(
        "🏎️ <b>Bavaria Motors</b>\n\n"
        "Все модели BMW в одном месте!\n"
        "Выбери серию и узнай подробности.",
        parse_mode="HTML",
        reply_markup=main_menu()
    )


@router.callback_query(F.data == "main")
async def main_callback(callback: CallbackQuery):
    await callback.message.edit_text(
        "🏎️ <b>Bavaria Motors</b>\n\n"
        "Выбери действие:",
        parse_mode="HTML",
        reply_markup=main_menu()
    )
    await callback.answer()


@router.callback_query(F.data == "models")
async def models_callback(callback: CallbackQuery):
    await callback.message.edit_text(
        "🏎️ <b>Выбери серию BMW</b>\n\n"
        "1 серия - Хэтчбеки\n"
        "2 серия - Купе\n"
        "3 серия - Седаны легенда\n"
        "4 серия - Стильные купе\n"
        "5 серия - Бизнес седаны\n"
        "6 серия - Роскошные купе\n"
        "7 серия - Флагманы\n"
        "X серия - Внедорожники\n"
        "M серия - Спортивные",
        parse_mode="HTML",
        reply_markup=series_menu()
    )
    await callback.answer()


@router.callback_query(F.data == "about")
async def about_callback(callback: CallbackQuery):
    await callback.message.edit_text(
        "🏎️ <b>Bavaria Motors</b>\n\n"
        "Версия: 0.1.0\n"
        "Автор: Илья\n\n"
        "Канал автора: https://t.me/IlyFreCode\n",
        parse_mode="HTML",
        reply_markup=InlineKeyboardBuilder()
        .button(text="Назад", callback_data="main")
        .as_markup()
    )
    await callback.answer()


@router.callback_query(F.data.startswith("ser_"))
async def series_callback(callback: CallbackQuery):
    encoded = callback.data.replace("ser_", "")
    series = decode(encoded)
    
    await callback.message.edit_text(
        f"🏎️ <b>{series}</b>\n\n"
        f"Выбери модель:",
        parse_mode="HTML",
        reply_markup=models_menu(series)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("mod_"))
async def model_callback(callback: CallbackQuery):
    data = callback.data.replace("mod_", "")
    parts = data.split("|")
    
    if len(parts) == 2:
        series = decode(parts[0])
        model_name = decode(parts[1])
        
        model = find_model(series, model_name)
        
        if model:
            text = f"🏎️ <b>{model['name']}</b>\n\n{model['desc']}"
            image_path = os.path.join(IMAGE_PATH, model['image'])
            
            try:
                if os.path.exists(image_path):
                    photo = FSInputFile(image_path)
                    await callback.message.answer_photo(
                        photo=photo,
                        caption=text,
                        parse_mode="HTML"
                    )
                else:
                    await callback.message.answer(text, parse_mode="HTML")
            except:
                await callback.message.answer(text, parse_mode="HTML")
            
            encoded_series = encode(series)
            await callback.message.answer(
                "Что дальше?",
                reply_markup=InlineKeyboardBuilder()
                .button(text="Назад к моделям", callback_data=f"ser_{encoded_series}")
                .button(text="Главное меню", callback_data="main")
                .adjust(1)
                .as_markup()
            )
    
    await callback.answer()


def register_handlers(dp):
    dp.include_router(router)