import os
import asyncio
from dotenv import load_dotenv

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    FSInputFile,
    InputMediaPhoto,
)
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup


load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID")

if not TELEGRAM_BOT_TOKEN:
    raise RuntimeError("Missing TELEGRAM_BOT_TOKEN in .env")

bot = Bot(token=TELEGRAM_BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())


class LeadForm(StatesGroup):
    collecting = State()


# =========================
# MEDIA GROUP STORAGE
# =========================

MEDIA_GROUPS = {}
MEDIA_GROUP_TASKS = {}


# =========================
# CONTENT
# =========================

MODEL_CATEGORIES = {
    "tshirts": {
        "title": "Футболки",
        "intro": "Базовые футболки в relaxed и oversize посадке. Можно адаптировать под мерч, форму, подарочный набор или брендированную капсулу.",
        "items": {
            "u2010_tshirt_relaxed": {
                "title": "Футболка унисекс Relaxed fit U2010",
                "text": (
                    "Прямой силуэт и стандартное плечо.\n"
                    "Горловина и плечевые швы усилены киперной лентой для стабильности формы.\n\n"
                    "Материалы:\n"
                    "— Кулирка 200 г/м, 92% хлопок / 8% лайкра — мин. тираж 50 ед., от 1720 руб./ед.\n"
                    "— Френч-терри 240 г/м, 92% хлопок / 8% лайкра — мин. тираж 40 ед., от 1890 руб./ед.\n"
                    "— Кулирка 300 г/м, 100% хлопок — мин. тираж 40 ед., от 2320 руб./ед.\n\n"
                    "Стоимость брендирования рассчитывается отдельно."
                ),
            },
            "u2020_tshirt_oversize": {
                "title": "Футболка унисекс oversize fit U2020",
                "text": (
                    "Свободный силуэт oversize со спущенным плечом.\n"
                    "Горловина и плечевые швы усилены киперной лентой.\n\n"
                    "Материалы:\n"
                    "— Кулирка 200 г/м, 92% хлопок / 8% лайкра — мин. тираж 50 ед., от 1880 руб./ед.\n"
                    "— Френч-терри 240 г/м, 92% хлопок / 8% лайкра — мин. тираж 40 ед., от 2090 руб./ед.\n"
                    "— Кулирка 300 г/м, 100% хлопок — мин. тираж 40 ед., от 2620 руб./ед.\n\n"
                    "Стоимость брендирования рассчитывается отдельно."
                ),
            },
        },
    },
    "longsleeves": {
        "title": "Лонгсливы",
        "intro": "Лонгсливы и бадлоны для более спокойного мерча, формы, комплектов и сезонных проектов.",
        "items": {
            "u2012_longsleeve_relaxed": {
                "title": "Лонгслив унисекс Relaxed fit U2012",
                "text": (
                    "Прямой силуэт с классической посадкой.\n"
                    "Горловина и плечевые швы усилены киперной лентой.\n\n"
                    "Материалы:\n"
                    "— Кулирка 200 г/м, 92% хлопок / 8% лайкра — мин. тираж 50 ед., от 2160 руб./ед.\n"
                    "— Френч-терри 240 г/м, 92% хлопок / 8% лайкра — мин. тираж 40 ед., от 2420 руб./ед.\n"
                    "— Кулирка 300 г/м, 100% хлопок — мин. тираж 40 ед., от 3050 руб./ед.\n\n"
                    "Стоимость брендирования рассчитывается отдельно."
                ),
            },
            "u2022_longsleeve_oversize": {
                "title": "Лонгслив унисекс oversize fit U2022",
                "text": (
                    "Свободный силуэт oversize, спущенное плечо.\n"
                    "Горловина и плечевые швы усилены киперной лентой.\n\n"
                    "Материалы:\n"
                    "— Кулирка 200 г/м, 92% хлопок / 8% лайкра — мин. тираж 50 ед., от 2250 руб./ед.\n"
                    "— Френч-терри 240 г/м, 92% хлопок / 8% лайкра — мин. тираж 40 ед., от 2520 руб./ед.\n"
                    "— Кулирка 300 г/м, 100% хлопок — мин. тираж 40 ед., от 3200 руб./ед.\n\n"
                    "Стоимость брендирования рассчитывается отдельно."
                ),
            },
            "u2013_turtleneck_relaxed": {
                "title": "Бадлон унисекс Relaxed fit U2013",
                "text": (
                    "Прямой силуэт с воротником-стойкой.\n"
                    "Горловина усилена киперной лентой, рукава с манжетами.\n\n"
                    "Материалы:\n"
                    "— Кулирка 200 г/м, 92% хлопок / 8% лайкра — мин. тираж 50 ед., от 2210 руб./ед.\n"
                    "— Френч-терри 240 г/м, 92% хлопок / 8% лайкра — мин. тираж 40 ед., от 2460 руб./ед.\n"
                    "— Кулирка 300 г/м, 100% хлопок — мин. тираж 40 ед., от 3110 руб./ед.\n\n"
                    "Стоимость брендирования рассчитывается отдельно."
                ),
            },
        },
    },
    "sweats": {
        "title": "Толстовки",
        "intro": "Худи, зип-худи, свитшоты, олимпийки и джемперы. Основная категория для мерча, формы, подарочных наборов и командной одежды.",
        "items": {
            "u2110_hoodie_relaxed": {
                "title": "Худи унисекс Relaxed fit U2110",
                "text": (
                    "Прямой силуэт с капюшоном на подкладе.\n"
                    "Классическая конструкция с карманом-кенгуру.\n\n"
                    "Материалы:\n"
                    "— Футер-петля 320 г/м, 85% хлопок / 15% полиэстер — мин. тираж 30 ед., от 3950 руб./ед.\n"
                    "— Футер-петля 470 г/м, 100% хлопок — мин. тираж 20 ед., от 5640 руб./ед.\n\n"
                    "Стоимость брендирования рассчитывается отдельно."
                ),
            },
            "u2111_zip_hoodie_relaxed": {
                "title": "Зип-худи унисекс Relaxed fit U2111",
                "text": (
                    "Прямой силуэт с капюшоном.\n"
                    "Центральная молния и вместительные боковые карманы.\n\n"
                    "Материалы:\n"
                    "— Футер-петля 320 г/м, 85% хлопок / 15% полиэстер — мин. тираж 30 ед., от 4630 руб./ед.\n"
                    "— Футер-петля 470 г/м, 100% хлопок — мин. тираж 20 ед., от 6610 руб./ед.\n\n"
                    "Стоимость брендирования рассчитывается отдельно."
                ),
            },
            "u2112_sweatshirt_relaxed": {
                "title": "Свитшот унисекс Relaxed fit U2112",
                "text": (
                    "Прямой силуэт и стандартное плечо.\n"
                    "Горловина и плечевые швы усилены киперной лентой.\n\n"
                    "Материалы:\n"
                    "— Футер-петля 320 г/м, 85% хлопок / 15% полиэстер — мин. тираж 30 ед., от 3440 руб./ед.\n"
                    "— Футер-петля 470 г/м, 100% хлопок — мин. тираж 20 ед., от 4970 руб./ед.\n\n"
                    "Стоимость брендирования рассчитывается отдельно."
                ),
            },
            "u2113_track_jacket_relaxed": {
                "title": "Олимпийка унисекс Relaxed fit U2113",
                "text": (
                    "Прямой силуэт с воротником-стойкой.\n"
                    "Центральная молния и боковые карманы.\n\n"
                    "Материалы:\n"
                    "— Футер-петля 320 г/м, 85% хлопок / 15% полиэстер — мин. тираж 30 ед., от 4630 руб./ед.\n"
                    "— Футер-петля 470 г/м, 100% хлопок — мин. тираж 20 ед., от 6490 руб./ед.\n\n"
                    "Стоимость брендирования рассчитывается отдельно."
                ),
            },
            "u2120_hoodie_oversize": {
                "title": "Худи унисекс oversize fit U2120",
                "text": (
                    "Свободный силуэт oversize.\n"
                    "Объёмный капюшон с воротником и карман-кенгуру.\n\n"
                    "Материалы:\n"
                    "— Футер-петля 320 г/м, 85% хлопок / 15% полиэстер — мин. тираж 30 ед., от 4080 руб./ед.\n"
                    "— Футер-петля 470 г/м, 100% хлопок — мин. тираж 20 ед., от 6130 руб./ед.\n\n"
                    "Стоимость брендирования рассчитывается отдельно."
                ),
            },
            "u2121_zip_hoodie_oversize": {
                "title": "Зип-худи унисекс oversize fit U2121",
                "text": (
                    "Свободный силуэт oversize с капюшоном.\n"
                    "Центральная молния и прорезные карманы.\n\n"
                    "Материалы:\n"
                    "— Футер-петля 320 г/м, 85% хлопок / 15% полиэстер — мин. тираж 30 ед., от 4880 руб./ед.\n"
                    "— Футер-петля 470 г/м, 100% хлопок — мин. тираж 20 ед., от 6730 руб./ед.\n\n"
                    "Стоимость брендирования рассчитывается отдельно."
                ),
            },
            "u2123_jumper_oversize": {
                "title": "Джемпер унисекс oversize fit U2123",
                "text": (
                    "Свободный силуэт с воротником-стойкой.\n"
                    "Застёжка на молнии и усиленная горловина.\n\n"
                    "Материалы:\n"
                    "— Футер-петля 320 г/м, 85% хлопок / 15% полиэстер — мин. тираж 30 ед., от 3800 руб./ед.\n"
                    "— Футер-петля 470 г/м, 100% хлопок — мин. тираж 20 ед., от 5330 руб./ед.\n\n"
                    "Стоимость брендирования рассчитывается отдельно."
                ),
            },
            "u2132_sweatshirt_oversize": {
                "title": "Свитшот унисекс oversize fit U2132",
                "text": (
                    "Свободный силуэт oversize.\n"
                    "Рукав реглан и расширенная горловина.\n\n"
                    "Материалы:\n"
                    "— Футер-петля 320 г/м, 85% хлопок / 15% полиэстер — мин. тираж 30 ед., от 3610 руб./ед.\n"
                    "— Футер-петля 470 г/м, 100% хлопок — мин. тираж 20 ед., от 5280 руб./ед.\n\n"
                    "Стоимость брендирования рассчитывается отдельно."
                ),
            },
        },
    },
    "pants": {
        "title": "Брюки",
        "intro": "Брюки для комплектов, формы, спортивных и casual-проектов.",
        "items": {
            "u0420_sport_pants": {
                "title": "Брюки унисекс прямые спорт U0420",
                "text": (
                    "Прямой силуэт с манжетами.\n"
                    "Пояс на резинке со шнурком и боковые карманы.\n\n"
                    "Материалы:\n"
                    "— Футер-петля 320 г/м, 85% хлопок / 15% полиэстер — мин. тираж 30 ед., от 3610 руб./ед.\n"
                    "— Футер-петля 470 г/м, 100% хлопок — мин. тираж 20 ед., от 5280 руб./ед.\n\n"
                    "Стоимость брендирования рассчитывается отдельно."
                ),
            },
        },
    },
    "shirts": {
        "title": "Рубашки",
        "intro": "Рубашки и овершорты для формы, капсул, ресторанных проектов, летних запусков и брендированной одежды.",
        "items": {
            "overshirt": {
                "title": "Рубашка-овершорт унисекс oversize fit U2010",
                "text": (
                    "Свободная посадка с фигурной линией низа.\n"
                    "Накладной нагрудный карман.\n\n"
                    "Материалы:\n"
                    "— Твилл 200 г/м, 97% хлопок / 3% эластан — мин. тираж 30 ед., от 6080 руб./ед.\n"
                    "— Твилл 300 г/м, 100% хлопок — мин. тираж 30 ед., от 7040 руб./ед.\n"
                    "— Твилл 400 г/м, 100% хлопок — мин. тираж 20 ед., от 8010 руб./ед.\n\n"
                    "Стоимость брендирования рассчитывается отдельно."
                ),
            },
            "hawaiian_shirt": {
                "title": "Рубашка-гавайка унисекс oversize fit U2010",
                "text": (
                    "Свободный силуэт с отложным воротником.\n"
                    "Застёжка на пуговицы и укороченный рукав.\n\n"
                    "Материалы:\n"
                    "— Твилл 200 г/м, 97% хлопок / 3% эластан — мин. тираж 30 ед., от 4870 руб./ед.\n"
                    "— Твилл 300 г/м, 100% хлопок — мин. тираж 30 ед., от 5500 руб./ед.\n"
                    "— Твилл 400 г/м, 100% хлопок — мин. тираж 20 ед., от 6130 руб./ед.\n\n"
                    "Стоимость брендирования рассчитывается отдельно."
                ),
            },
        },
    },
    "vests": {
        "title": "Жилеты",
        "intro": "Жилеты для формы, outdoor-проектов, событий, команд и функционального мерча.",
        "items": {
            "padded_vest": {
                "title": "Жилет утеплённый унисекс oversize fit U2010",
                "text": (
                    "Прямой силуэт с воротником-стойкой.\n"
                    "Центральная молния с ветрозащитной планкой и карманы на молнии.\n\n"
                    "Материалы:\n"
                    "— Плащёвка 120 г/м, 100% полиэстер — мин. тираж 50 ед., от 3890 руб./ед.\n"
                    "— Плащёвка 140 г/м, 100% полиэстер — мин. тираж 50 ед., от 4110 руб./ед.\n"
                    "— Нейлон 160 г/м, 60% хлопок / 40% нейлон — мин. тираж 50 ед., от 4440 руб./ед.\n\n"
                    "Стоимость брендирования рассчитывается отдельно."
                ),
            },
            "cargo_vest": {
                "title": "Жилет карго унисекс oversize fit U2010",
                "text": (
                    "Прямой силуэт с большим вырезом.\n"
                    "7 накладных и прорезных карманов на молнии.\n\n"
                    "Материалы:\n"
                    "— Плащёвка 120 г/м, 100% полиэстер — мин. тираж 50 ед., от 5640 руб./ед.\n"
                    "— Плащёвка 140 г/м, 100% полиэстер — мин. тираж 50 ед., от 6430 руб./ед.\n"
                    "— Твилл 300 г/м, 100% хлопок — мин. тираж 30 ед., от 6770 руб./ед.\n\n"
                    "Стоимость брендирования рассчитывается отдельно."
                ),
            },
        },
    },
    "windbreakers": {
        "title": "Ветровки",
        "intro": "Ветровки для команд, ивентов, outdoor-проектов и брендированной верхней одежды.",
        "items": {
            "u1650_windbreaker": {
                "title": "Ветровка унисекс свободная U1650",
                "text": (
                    "Свободный силуэт с капюшоном на воротнике и козырьком.\n"
                    "Регулировка по капюшону и поясу, центральная молния с ветрозащитной планкой.\n"
                    "Боковые карманы встроены в швы.\n\n"
                    "Материалы:\n"
                    "— Плащёвка 120 г/м, 100% полиэстер — мин. тираж 50 ед., от 6270 руб./ед.\n"
                    "— Плащёвка 140 г/м, 100% полиэстер — мин. тираж 50 ед., от 6760 руб./ед.\n"
                    "— Нейлон 160 г/м, 60% хлопок / 40% нейлон — мин. тираж 50 ед., от 7480 руб./ед.\n\n"
                    "Стоимость брендирования рассчитывается отдельно."
                ),
            },
        },
    },
    "accessories": {
        "title": "Аксессуары",
        "intro": "Аксессуары помогают собрать образ и удержать проект в единой логике.",
        "items": {
            "shopper": {"title": "Шоппер", "text": "Мин. тираж 100 ед. Базовая расценка от 500 руб./ед."},
            "tote": {"title": "Тоут", "text": "Мин. тираж 50 ед. Базовая расценка от 1500 руб./ед."},
            "sling": {"title": "Слинг", "text": "Мин. тираж 30 ед. Базовая расценка от 2500 руб./ед."},
            "cap": {"title": "Кепка", "text": "Мин. тираж 30 ед. Базовая расценка от 1000 руб./ед."},
            "beanie": {"title": "Шапка бини", "text": "Мин. тираж 100 ед. Базовая расценка от 1000 руб./ед."},
            "ushanka": {"title": "Шапка ушанка", "text": "Мин. тираж 50 ед. Базовая расценка от 2000 руб./ед."},
            "scarf": {"title": "Шарф", "text": "Мин. тираж 100 ед. Базовая расценка от 2000 руб./ед."},
            "socks": {"title": "Носки", "text": "Мин. тираж 100 ед. Базовая расценка от 500 руб./ед."},
            "gloves": {"title": "Перчатки", "text": "Мин. тираж 50 ед. Базовая расценка от 2000 руб./ед."},
            "belt": {"title": "Ремень", "text": "Мин. тираж 30 ед. Базовая расценка от 2500 руб./ед."},
            "sleep_mask": {"title": "Маска для сна", "text": "Мин. тираж 30 ед. Базовая расценка от 1000 руб./ед."},
            "cardholder": {"title": "Кардхолдер", "text": "Мин. тираж 100 ед. Базовая расценка от 500 руб./ед."},
            "apron": {"title": "Фартук", "text": "Мин. тираж 50 ед. Базовая расценка от 1000 руб./ед."},
            "snood": {"title": "Снуд", "text": "Мин. тираж 100 ед. Базовая расценка от 1000 руб./ед."},
        },
    },
    "packaging": {
        "title": "Упаковка",
        "intro": "Упаковка влияет на восприятие вещи не меньше, чем сама одежда.",
        "items": {
            "matte_zip": {
                "title": "Матовый зип-пакет с маркировкой",
                "text": "Плотный пакет и стикер с информацией. Мин. тираж 1 ед. Базовая расценка: бесплатно.",
            },
            "branded_zip": {
                "title": "Зип-пакет брендированный",
                "text": "Пакет с принтом вашего фирменного стиля. Мин. тираж 100 ед. Базовая расценка от 80 руб./ед.",
            },
            "branded_box": {
                "title": "Коробка брендированная",
                "text": "Складной гофрокороб с принтом. Мин. тираж 100 ед. Базовая расценка от 200 руб./ед.",
            },
            "dust_bag": {
                "title": "Пыльник",
                "text": "Тканевая сумка для продукции. Мин. тираж 50 ед. Базовая расценка от 500 руб./ед.",
            },
            "gift_box": {
                "title": "Подарочная коробка",
                "text": "Любой формат премиум-упаковки. Мин. тираж 100 ед. Базовая расценка от 1000 руб./ед.",
            },
            "hang_tags": {
                "title": "Навесные бирки",
                "text": "Картонные, пластиковые или бумажные. Мин. тираж 100 ед. Базовая расценка от 5 руб./ед.",
            },
            "packaging_concept": {
                "title": "Разработка концепции упаковки",
                "text": "От визуализации до готового изделия. Мин. тираж 100 ед. Базовая расценка от 20000 руб.",
            },
        },
    },
}


SERVICES = {
    "concept": {
        "title": "Концепция проекта",
        "text": "Помогаем собрать идею проекта до уровня понятной продуктовой системы.\n\nПодходит, если нужно понять, какой должна быть форма, мерч или капсула: какие изделия, настроение, материалы, детали, подача и логика комплекта.",
    },
    "model_development": {
        "title": "Разработка модели",
        "text": "Подходит, если нужна конкретная вещь под задачу бренда: куртка, худи, жилет, брюки, сумка или аксессуар.\n\nЧто входит:\n— разбор задачи и референсов\n— силуэт и конструктивная логика\n— подбор материалов\n— образец\n— подготовка к тиражу",
    },
    "production": {
        "title": "Производство тиража",
        "text": "Производим партии изделий по готовому ТЗ, образцу или разработанной модели.\n\nМожем подключаться к материалам, подрядчикам, брендированию, комплектации и контролю качества.",
    },
    "branding": {
        "title": "Брендирование",
        "text": "Подбираем технику нанесения под изделие, материал, бюджет и визуальную задачу.\n\nВозможны вышивка, жаккард, печать, flex, DTG, патчи, бирки, ленты и комбинированные решения.",
    },
    "dyeing": {
        "title": "Крашение и варка",
        "text": "Крашение помогает попасть в нужный оттенок, а варка — изменить характер изделия и получить нужный визуальный эффект.\n\nПодходит для футболок, лонгсливов, рубашек, сумок, свитшотов, худи, курток и других изделий.",
    },
    "packaging": {
        "title": "Упаковка и комплектация",
        "text": "Собираем упаковку и комплектацию так, чтобы проект выглядел цельно: коробки, пакеты, вкладыши, бирки, наборы, маркировка и подготовка к выдаче.",
    },
    "shooting": {
        "title": "Съёмка / визуальная подача",
        "text": "Помогаем показать готовый продукт: предметная съёмка, каталожная подача, контент для презентации, сайта, внутреннего запуска или соцсетей.",
    },
    "turnkey": {
        "title": "Проект под ключ",
        "text": "Берём проект целиком: от идеи и разработки до тиража, брендирования, упаковки и подачи.\n\nПодходит, если нужен не набор отдельных операций, а цельный продукт.",
    },
}


CASES = {
    "alice_lab": {
        "title": "Лаборатория Алисы / Яндекс",
        "text": "700 комплектов: анораки с шерпа-подкладкой и тяжёлые футболки с брендированными деталями.\n\nЧто было важно:\n— сохранить единый визуальный язык\n— попасть в жёсткий срок\n— собрать комплект, а не набор случайных изделий\n— удержать качество на тираже",
    },
    "ges": {
        "title": "ГЭС-2 / VAC foundation",
        "text": "Проект про точность, небольшие тиражи, тестовые образцы, согласование кроя и постоянную работу с деталями.",
    },
    "yandex_search": {
        "title": "Поиск Яндекс",
        "text": "1600 ветровок для команды поиска: полный цикл, индивидуальные молнии, силиконовая бирка, рефлективная печать и контроль качества на масштабе.",
    },
    "plot": {
        "title": "PLOTNO",
        "text": "Форма для события: жилеты в фирменном цвете, аккуратное брендирование, чистая обработка и цельная визуальная система.",
    },
    "brands": {
        "title": "Работа с брендами",
        "text": "Проекты с дизайнерскими брендами, где особенно важны конструкция, материалы, обработка, образцы и сохранение качества на тираже.",
    },
}


SCENARIOS = {
    "fast_quote": {
        "title": "Быстрый расчёт по ТЗ",
        "text": "Подходит, если у вас уже есть ТЗ, референсы, макеты, образец или пример изделия.\n\nМы сможем быстрее оценить бюджет, сроки, риски и следующий шаг.",
        "fields": [
            ("company", "Как вас зовут и какую компанию / проект вы представляете?"),
            ("task", "Что нужно произвести?"),
            ("quantity", "Какой тираж?"),
            ("materials", "Какие материалы, изделия или техники брендирования уже заложены в ТЗ?"),
            ("files", "Есть ли ТЗ, лекала, макеты, брендбук или фото? Можно прислать одно или несколько фото / файлов. Если материалов пока нет — напишите «пока нет»."),
            ("deadline", "Есть ли желаемый срок или крайняя дата?"),
            ("budget", "Есть ли ориентир по бюджету? Если нет — так и напишите."),
            ("contact", "Как удобнее связаться? Если Telegram подходит — напишите «тут»."),
            ("comment", "Есть ли ещё важные детали? Если нет — напишите «нет»."),
        ],
    },
    "team_uniform": {
        "title": "Форма для команды",
        "text": "Подходит для ресторанов, офисов, сервисных команд, ивентов и проектов с постоянным персоналом.\n\nМожно начать с идеи, референсов, брендбука или готового ТЗ.",
        "fields": [
            ("company", "Как вас зовут и какую компанию / проект вы представляете?"),
            ("team", "Для какой команды нужна форма? Где и как она будет использоваться?"),
            ("task", "Что должно получиться: комплект, отдельная модель, капсула, сезонная форма?"),
            ("quantity", "Какой примерный тираж?"),
            ("deadline", "Есть ли желаемый срок или крайняя дата?"),
            ("references", "Есть ли брендбук, референсы, примеры или фото? Можно прислать одно или несколько фото / файлов. Если материалов пока нет — напишите «пока нет»."),
            ("development", "Нужна разработка с нуля или есть готовая модель / ТЗ?"),
            ("budget", "Есть ли ориентир по бюджету? Если нет — так и напишите."),
            ("contact", "Как удобнее связаться? Если Telegram подходит — напишите «тут»."),
        ],
    },
    "event_merch": {
        "title": "Мерч под событие",
        "text": "Для конференций, запусков, внутренних мероприятий, подарочных наборов и специальных проектов.\n\nПомогаем собрать не просто набор вещей, а цельный продукт.",
        "fields": [
            ("company", "Как вас зовут и какую компанию / проект вы представляете?"),
            ("event", "Что за событие или запуск?"),
            ("items", "Какие изделия рассматриваете? Если пока не знаете — так и напишите."),
            ("quantity", "Какой примерный тираж?"),
            ("deadline", "К какому сроку нужен проект?"),
            ("references", "Есть ли референсы, брендбук или примеры? Можно прислать одно или несколько фото / файлов. Если материалов пока нет — напишите «пока нет»."),
            ("budget", "Есть ли ориентир по бюджету?"),
            ("contact", "Как удобнее связаться? Если Telegram подходит — напишите «тут»."),
        ],
    },
    "brand_capsule": {
        "title": "Капсула для бренда",
        "text": "Подходит, если нужно собрать небольшую линейку изделий: для продажи, запуска, команды, события или подарочного проекта.",
        "fields": [
            ("company", "Как вас зовут и какой бренд / проект вы представляете?"),
            ("goal", "Для чего нужна капсула: продажа, команда, событие, PR, подарок, другое?"),
            ("items", "Какие изделия хотите включить?"),
            ("quantity", "Какой примерный тираж по изделиям?"),
            ("style", "Какое настроение или визуальный ориентир у проекта?"),
            ("deadline", "Есть ли желаемый срок?"),
            ("references", "Есть ли референсы, брендбук, эскизы или примеры? Можно прислать одно или несколько фото / файлов. Если материалов пока нет — напишите «пока нет»."),
            ("budget", "Есть ли ориентир по бюджету?"),
            ("contact", "Как удобнее связаться?"),
        ],
    },
    "one_model": {
        "title": "Разработка одной модели",
        "text": "Подходит, если нужна одна точная вещь: куртка, худи, жилет, брюки, сумка, аксессуар или нестандартная модель.",
        "fields": [
            ("company", "Как вас зовут и какую компанию / проект вы представляете?"),
            ("model", "Какую модель нужно разработать?"),
            ("use", "Для чего она будет использоваться?"),
            ("references", "Есть ли референсы, фото, образец или похожее изделие? Можно прислать одно или несколько фото / файлов. Если материалов пока нет — напишите «пока нет»."),
            ("production", "Нужен только образец или дальнейший тираж тоже?"),
            ("quantity", "Если планируется тираж — какой примерно?"),
            ("deadline", "Есть ли желаемый срок?"),
            ("budget", "Есть ли ориентир по бюджету?"),
            ("contact", "Как удобнее связаться?"),
        ],
    },
    "repeat_item": {
        "title": "Повтор / доработка изделия",
        "text": "Подходит, если есть существующее изделие, которое нужно повторить, улучшить, адаптировать или произвести в тираже.",
        "fields": [
            ("company", "Как вас зовут и какую компанию / проект вы представляете?"),
            ("item", "Что за изделие нужно повторить или доработать?"),
            ("change", "Нужно повторить точно или улучшить / изменить?"),
            ("problem", "Какие проблемы есть с текущей моделью, если они есть?"),
            ("sample", "Есть ли образец, фото, лекала или ТЗ? Можно прислать одно или несколько фото / файлов. Если материалов пока нет — напишите «пока нет»."),
            ("quantity", "Какой примерный тираж?"),
            ("deadline", "Есть ли желаемый срок?"),
            ("budget", "Есть ли ориентир по бюджету?"),
            ("contact", "Как удобнее связаться?"),
        ],
    },
    "turnkey": {
        "title": "Проект под ключ",
        "text": "Подходит, если нужно собрать проект целиком: идея, модели, материалы, образцы, тираж, брендирование, упаковка и подача.",
        "fields": [
            ("company", "Как вас зовут и какую компанию / проект вы представляете?"),
            ("goal", "Что за проект вы хотите запустить?"),
            ("audience", "Для кого этот проект: команда, клиенты, гости, партнёры, покупатели?"),
            ("items", "Какие изделия или комплект вы примерно представляете?"),
            ("quantity", "Какой примерный тираж?"),
            ("deadline", "Есть ли желаемый срок?"),
            ("references", "Есть ли брендбук, референсы или примеры? Можно прислать одно или несколько фото / файлов. Если материалов пока нет — напишите «пока нет»."),
            ("budget", "Есть ли ориентир по бюджету?"),
            ("contact", "Как удобнее связаться?"),
        ],
    },
}


GENERAL_LEAD_OPTIONS = {
    "tz": {"title": "Есть готовое ТЗ", "scenario": "fast_quote"},
    "idea": {
        "title": "Есть идея / референсы",
        "fields": [
            ("company", "Как вас зовут и какую компанию / проект вы представляете?"),
            ("idea", "Опишите идею проекта в двух-трёх предложениях."),
            ("items", "Какие изделия рассматриваете?"),
            ("quantity", "Какой примерный тираж?"),
            ("deadline", "Есть ли желаемый срок?"),
            ("references", "Есть ли референсы, брендбук или примеры? Можно прислать одно или несколько фото / файлов. Если материалов пока нет — напишите «пока нет»."),
            ("budget", "Есть ли ориентир по бюджету?"),
            ("contact", "Как удобнее связаться?"),
        ],
    },
    "from_scratch": {"title": "Нужно разработать с нуля", "fields": SCENARIOS["turnkey"]["fields"]},
    "repeat": {"title": "Нужно повторить / доработать изделие", "scenario": "repeat_item"},
    "unknown": {
        "title": "Пока не знаю",
        "fields": [
            ("company", "Как вас зовут и какую компанию / проект вы представляете?"),
            ("context", "Расскажите коротко, что происходит и зачем вам одежда / форма / мерч."),
            ("rough_idea", "Есть ли хотя бы примерное понимание изделий или формата?"),
            ("quantity", "Есть ли примерный тираж? Можно написать «пока не знаю»."),
            ("deadline", "Есть ли срок, к которому нужно успеть?"),
            ("budget", "Есть ли ориентир по бюджету?"),
            ("contact", "Как удобнее связаться?"),
        ],
    },
}


PRESENTATION_SERIES = {
    "catalog": {
        "title": "Каталог UNIFORMS",
        "path": "assets/presentations/catalog",
        "after_text": "Что дальше?",
        "keyboard": "catalog_after",
    },
    "about": {
        "title": "О UNIFORMS",
        "path": "assets/presentations/about",
        "after_text": "Что дальше?",
        "keyboard": "about_after",
    },
    "approach": {
        "title": "Подход UNIFORMS",
        "path": "assets/presentations/approach",
        "after_text": "Что дальше?",
        "keyboard": "approach_after",
    },
    "alice_lab": {
        "title": "Лаборатория Алисы / Яндекс",
        "path": "assets/presentations/cases/alice_lab",
        "after_text": "Что дальше?",
        "keyboard": "case_alice_after",
    },
    "ges": {
        "title": "ГЭС-2 / VAC foundation",
        "path": "assets/presentations/cases/ges",
        "after_text": "Что дальше?",
        "keyboard": "case_ges_after",
    },
    "yandex_search": {
        "title": "Поиск Яндекс",
        "path": "assets/presentations/cases/yandex_search",
        "after_text": "Что дальше?",
        "keyboard": "case_yandex_search_after",
    },
    "plot": {
        "title": "PLOTNO",
        "path": "assets/presentations/cases/plot",
        "after_text": "Что дальше?",
        "keyboard": "case_plot_after",
    },
    "brands": {
        "title": "Работа с брендами",
        "path": "assets/presentations/cases/brands",
        "after_text": "Что дальше?",
        "keyboard": "brands_after",
    },
}

SECTION_IMAGES = {
    "start": "assets/presentations/about/about_01_cover.jpg",
    "catalog": "assets/presentations/catalog/catalog_04_model_range.jpg",
    "cases": "assets/presentations/cases/overview/cases_overview_01_intro.jpg",
    "about": "assets/presentations/about/about_02_what_we_do.jpg",
}


CATALOG_CATEGORY_IMAGES = {
    "tshirts": [
        "assets/presentations/catalog/catalog_05_tshirt_relaxed.jpg",
        "assets/presentations/catalog/catalog_12_tshirt_oversize.jpg",
    ],
    "longsleeves": [
        "assets/presentations/catalog/catalog_06_longsleeve_relaxed.jpg",
        "assets/presentations/catalog/catalog_07_turtleneck_relaxed.jpg",
        "assets/presentations/catalog/catalog_13_longsleeve_oversize.jpg",
    ],
    "sweats": [
        "assets/presentations/catalog/catalog_08_hoodie_relaxed.jpg",
        "assets/presentations/catalog/catalog_09_zip_hoodie_relaxed.jpg",
        "assets/presentations/catalog/catalog_10_sweatshirt_relaxed.jpg",
        "assets/presentations/catalog/catalog_11_track_jacket_relaxed.jpg",
        "assets/presentations/catalog/catalog_14_hoodie_oversize.jpg",
        "assets/presentations/catalog/catalog_15_zip_hoodie_oversize.jpg",
        "assets/presentations/catalog/catalog_16_jumper_oversize.jpg",
        "assets/presentations/catalog/catalog_17_sweatshirt_oversize.jpg",
    ],
    "pants": ["assets/presentations/catalog/catalog_18_pants.jpg"],
    "shirts": [
        "assets/presentations/catalog/catalog_19_overshirt.jpg",
        "assets/presentations/catalog/catalog_20_hawaiian_shirt.jpg",
    ],
    "vests": [
        "assets/presentations/catalog/catalog_21_padded_vest.jpg",
        "assets/presentations/catalog/catalog_22_cargo_vest.jpg",
    ],
    "windbreakers": ["assets/presentations/catalog/catalog_23_windbreaker.jpg"],
    "accessories": ["assets/presentations/catalog/catalog_25_accessories.jpg"],
    "packaging": ["assets/presentations/catalog/catalog_31_packaging.jpg"],
}

CATALOG_ITEM_IMAGES = {
    "u2010_tshirt_relaxed": "assets/presentations/catalog/catalog_05_tshirt_relaxed.jpg",
    "u2020_tshirt_oversize": "assets/presentations/catalog/catalog_12_tshirt_oversize.jpg",
    "u2012_longsleeve_relaxed": "assets/presentations/catalog/catalog_06_longsleeve_relaxed.jpg",
    "u2013_turtleneck_relaxed": "assets/presentations/catalog/catalog_07_turtleneck_relaxed.jpg",
    "u2022_longsleeve_oversize": "assets/presentations/catalog/catalog_13_longsleeve_oversize.jpg",
    "u2110_hoodie_relaxed": "assets/presentations/catalog/catalog_08_hoodie_relaxed.jpg",
    "u2111_zip_hoodie_relaxed": "assets/presentations/catalog/catalog_09_zip_hoodie_relaxed.jpg",
    "u2112_sweatshirt_relaxed": "assets/presentations/catalog/catalog_10_sweatshirt_relaxed.jpg",
    "u2113_track_jacket_relaxed": "assets/presentations/catalog/catalog_11_track_jacket_relaxed.jpg",
    "u2120_hoodie_oversize": "assets/presentations/catalog/catalog_14_hoodie_oversize.jpg",
    "u2121_zip_hoodie_oversize": "assets/presentations/catalog/catalog_15_zip_hoodie_oversize.jpg",
    "u2123_jumper_oversize": "assets/presentations/catalog/catalog_16_jumper_oversize.jpg",
    "u2132_sweatshirt_oversize": "assets/presentations/catalog/catalog_17_sweatshirt_oversize.jpg",
    "u0420_sport_pants": "assets/presentations/catalog/catalog_18_pants.jpg",
    "overshirt": "assets/presentations/catalog/catalog_19_overshirt.jpg",
    "hawaiian_shirt": "assets/presentations/catalog/catalog_20_hawaiian_shirt.jpg",
    "padded_vest": "assets/presentations/catalog/catalog_21_padded_vest.jpg",
    "cargo_vest": "assets/presentations/catalog/catalog_22_cargo_vest.jpg",
    "u1650_windbreaker": "assets/presentations/catalog/catalog_23_windbreaker.jpg",
    "shopper": "assets/presentations/catalog/catalog_25_accessories.jpg",
    "tote": "assets/presentations/catalog/catalog_25_accessories.jpg",
    "sling": "assets/presentations/catalog/catalog_25_accessories.jpg",
    "cap": "assets/presentations/catalog/catalog_25_accessories.jpg",
    "beanie": "assets/presentations/catalog/catalog_25_accessories.jpg",
    "ushanka": "assets/presentations/catalog/catalog_25_accessories.jpg",
    "scarf": "assets/presentations/catalog/catalog_25_accessories.jpg",
    "socks": "assets/presentations/catalog/catalog_25_accessories.jpg",
    "gloves": "assets/presentations/catalog/catalog_25_accessories.jpg",
    "belt": "assets/presentations/catalog/catalog_25_accessories.jpg",
    "sleep_mask": "assets/presentations/catalog/catalog_25_accessories.jpg",
    "cardholder": "assets/presentations/catalog/catalog_25_accessories.jpg",
    "apron": "assets/presentations/catalog/catalog_25_accessories.jpg",
    "snood": "assets/presentations/catalog/catalog_25_accessories.jpg",
    "matte_zip": "assets/presentations/catalog/catalog_31_packaging.jpg",
    "branded_zip": "assets/presentations/catalog/catalog_31_packaging.jpg",
    "branded_box": "assets/presentations/catalog/catalog_31_packaging.jpg",
    "dust_bag": "assets/presentations/catalog/catalog_31_packaging.jpg",
    "gift_box": "assets/presentations/catalog/catalog_31_packaging.jpg",
    "hang_tags": "assets/presentations/catalog/catalog_31_packaging.jpg",
    "packaging_concept": "assets/presentations/catalog/catalog_31_packaging.jpg",
}


# =========================
# KEYBOARDS
# =========================

def kb(rows):
    return InlineKeyboardMarkup(inline_keyboard=rows)


def button(text, data):
    return InlineKeyboardButton(text=text, callback_data=data)


def main_menu_keyboard():
    return kb([
        [button("Каталог моделей", "menu:catalog")],
        [button("Услуги", "menu:services")],
        [button("Кейсы", "menu:cases")],
        [button("Сценарии", "menu:scenarios")],
        [button("Оставить заявку", "lead:menu")],
        [button("О UNIFORMS", "menu:about")],
        [button("Связаться с человеком", "menu:contact")],
    ])


def catalog_keyboard():
    rows = [[button("Изучить весь каталог", "series:catalog")]]
    rows.extend([[button(data["title"], f"catalog:{key}")] for key, data in MODEL_CATEGORIES.items()])
    rows.append([button("← В главное меню", "menu:main")])
    return kb(rows)


def catalog_category_keyboard(category_key):
    return kb([
        [button("Запросить расчёт по категории", f"lead:category:{category_key}")],
        [button("Выбрать другую категорию", "menu:catalog")],
        [button("Изучить весь каталог", "series:catalog")],
        [button("← В главное меню", "menu:main")],
    ])


def model_keyboard(category_key, item_key):
    return kb([
        [button("Запросить расчёт", f"lead:model:{category_key}:{item_key}")],
        [button("Посмотреть сценарии", "menu:scenarios")],
        [button("← Назад к категории", f"catalog:{category_key}")],
        [button("← В главное меню", "menu:main")],
    ])


def services_keyboard():
    rows = [[button(data["title"], f"service:{key}")] for key, data in SERVICES.items()]
    rows.append([button("← В главное меню", "menu:main")])
    return kb(rows)


def service_keyboard(service_key):
    return kb([
        [button("Оставить заявку по услуге", f"lead:service:{service_key}")],
        [button("Посмотреть кейсы", "menu:cases")],
        [button("← Назад к услугам", "menu:services")],
        [button("← В главное меню", "menu:main")],
    ])


def cases_keyboard():
    return kb([
        [button("Лаборатория Алисы / Яндекс", "series:alice_lab")],
        [button("ГЭС-2", "series:ges")],
        [button("Поиск Яндекс", "series:yandex_search")],
        [button("PLOTNO", "series:plot")],
        [button("Работа с брендами", "series:brands")],
        [button("← В главное меню", "menu:main")],
    ])


def case_keyboard(case_key):
    return kb([
        [button("Похожий проект", f"lead:case:{case_key}")],
        [button("Смотреть слайды", f"series:{case_key}")],
        [button("Сценарии", "menu:scenarios")],
        [button("← Назад к кейсам", "menu:cases")],
        [button("← В главное меню", "menu:main")],
    ])


def scenarios_keyboard():
    rows = [[button(data["title"], f"scenario:{key}")] for key, data in SCENARIOS.items()]
    rows.append([button("← В главное меню", "menu:main")])
    return kb(rows)


def scenario_keyboard(scenario_key):
    return kb([
        [button("Запустить сценарий", f"lead:scenario:{scenario_key}")],
        [button("Посмотреть кейсы", "menu:cases")],
        [button("← Назад к сценариям", "menu:scenarios")],
        [button("← В главное меню", "menu:main")],
    ])


def lead_menu_keyboard():
    rows = [[button(data["title"], f"lead:general:{key}")] for key, data in GENERAL_LEAD_OPTIONS.items()]
    rows.append([button("← В главное меню", "menu:main")])
    return kb(rows)


def after_series_keyboard(kind: str):
    if kind == "catalog_after":
        return kb([
            [button("Запросить расчёт по каталогу", "lead:general:idea")],
            [button("Выбрать категорию", "menu:catalog")],
            [button("Сценарии проекта", "menu:scenarios")],
            [button("← В главное меню", "menu:main")],
        ])
    if kind == "about_after":
        return kb([
            [button("Подход UNIFORMS", "series:approach")],
            [button("Каталог моделей", "menu:catalog")],
            [button("Кейсы", "menu:cases")],
            [button("Оставить заявку", "lead:menu")],
            [button("← В главное меню", "menu:main")],
        ])
    if kind == "approach_after":
        return kb([
            [button("Посмотреть кейсы", "menu:cases")],
            [button("Каталог моделей", "menu:catalog")],
            [button("Оставить заявку", "lead:menu")],
            [button("← В главное меню", "menu:main")],
        ])
    if kind == "case_alice_after":
        return kb([
            [button("Похожий проект", "lead:case:alice_lab")],
            [button("Другие кейсы", "menu:cases")],
            [button("Оставить заявку", "lead:menu")],
            [button("← В главное меню", "menu:main")],
        ])
    if kind == "case_ges_after":
        return kb([
            [button("Похожий проект", "lead:case:ges")],
            [button("Другие кейсы", "menu:cases")],
            [button("Оставить заявку", "lead:menu")],
            [button("← В главное меню", "menu:main")],
        ])
    if kind == "case_yandex_search_after":
        return kb([
            [button("Похожий проект", "lead:case:yandex_search")],
            [button("Другие кейсы", "menu:cases")],
            [button("Оставить заявку", "lead:menu")],
            [button("← В главное меню", "menu:main")],
        ])
    if kind == "case_plot_after":
        return kb([
            [button("Похожий проект", "lead:case:plot")],
            [button("Другие кейсы", "menu:cases")],
            [button("Оставить заявку", "lead:menu")],
            [button("← В главное меню", "menu:main")],
        ])
    if kind == "brands_after":
        return kb([
            [button("Обсудить похожий проект", "lead:general:idea")],
            [button("Другие кейсы", "menu:cases")],
            [button("Оставить заявку", "lead:menu")],
            [button("← В главное меню", "menu:main")],
        ])
    return kb([
        [button("Оставить заявку", "lead:menu")],
        [button("← В главное меню", "menu:main")],
    ])


# =========================
# HELPERS
# =========================

async def send_section_image(message: Message, image_path: str):
    if image_path and os.path.exists(image_path):
        await message.answer_photo(photo=FSInputFile(image_path))


async def send_photo_files(message: Message, files):
    existing_files = [file_path for file_path in files if file_path and os.path.exists(file_path)]
    for i in range(0, len(existing_files), 10):
        chunk = existing_files[i:i + 10]
        if len(chunk) == 1:
            await message.answer_photo(photo=FSInputFile(chunk[0]))
            continue
        media_group = [InputMediaPhoto(media=FSInputFile(file_path)) for file_path in chunk]
        await bot.send_media_group(chat_id=message.chat.id, media=media_group)


async def send_catalog_category_images(message: Message, category_key: str):
    files = CATALOG_CATEGORY_IMAGES.get(category_key, [])
    await send_photo_files(message, files)


async def send_catalog_item_image(message: Message, item_key: str, reply_markup=None):
    image_path = CATALOG_ITEM_IMAGES.get(item_key)
    if image_path and os.path.exists(image_path):
        await message.answer_photo(photo=FSInputFile(image_path), reply_markup=reply_markup)
        return True
    return False


async def send_main_menu(target):
    await send_section_image(target, SECTION_IMAGES.get("start"))
    text = (
        "Привет. Это UNIFORMS ASS — ассистент команды UNIFORMS.\n\n"
        "Здесь можно быстро понять, что мы делаем, посмотреть модели, услуги, кейсы, "
        "выбрать сценарий проекта или оставить заявку."
    )
    await target.answer(text, reply_markup=main_menu_keyboard())


def get_series_files(folder_path: str):
    if not os.path.exists(folder_path):
        return []
    allowed_extensions = (".jpg", ".jpeg", ".png", ".webp")
    files = []
    for filename in os.listdir(folder_path):
        if filename.startswith("."):
            continue
        if filename.lower().endswith(allowed_extensions):
            files.append(os.path.join(folder_path, filename))
    return sorted(files)


async def send_presentation_series(message: Message, series_key: str):
    series = PRESENTATION_SERIES.get(series_key)
    if not series:
        await message.answer("Серия не найдена.", reply_markup=main_menu_keyboard())
        return

    files = get_series_files(series["path"])
    if not files:
        await message.answer(
            f"Файлы для серии «{series['title']}» пока не найдены.\n\nПроверь папку: {series['path']}",
            reply_markup=main_menu_keyboard(),
        )
        return

    for i in range(0, len(files), 10):
        chunk = files[i:i + 10]
        if len(chunk) == 1:
            await message.answer_photo(photo=FSInputFile(chunk[0]))
            continue
        media_group = [InputMediaPhoto(media=FSInputFile(file_path)) for file_path in chunk]
        await bot.send_media_group(chat_id=message.chat.id, media=media_group)

    await message.answer(series["after_text"], reply_markup=after_series_keyboard(series["keyboard"]))


def make_attachment_from_message(message: Message):
    if message.photo:
        return {"type": "photo", "chat_id": message.chat.id, "message_id": message.message_id}
    if message.document:
        return {
            "type": "document",
            "chat_id": message.chat.id,
            "message_id": message.message_id,
            "filename": message.document.file_name,
        }
    if message.video:
        return {"type": "video", "chat_id": message.chat.id, "message_id": message.message_id}
    if message.voice:
        return {"type": "voice", "chat_id": message.chat.id, "message_id": message.message_id}
    return None


def answer_from_message(message: Message):
    attachments = []
    if message.text:
        return message.text.strip(), attachments

    attachment = make_attachment_from_message(message)
    if attachment:
        attachments.append(attachment)

    if message.photo:
        return "Фото / изображение", attachments
    if message.document:
        return f"Файл: {message.document.file_name}", attachments
    if message.video:
        return "Видео", attachments
    if message.voice:
        return "Голосовое сообщение", attachments

    return "Неподдерживаемый тип сообщения", attachments


def answer_from_media_group(messages):
    attachments = []
    captions = []

    photos = 0
    documents = 0
    videos = 0

    for message in messages:
        attachment = make_attachment_from_message(message)
        if attachment:
            attachments.append(attachment)
        if message.caption:
            captions.append(message.caption.strip())
        if message.photo:
            photos += 1
        elif message.document:
            documents += 1
        elif message.video:
            videos += 1

    parts = []
    if photos:
        parts.append(f"фото: {photos} шт.")
    if documents:
        parts.append(f"файлы: {documents} шт.")
    if videos:
        parts.append(f"видео: {videos} шт.")

    value = "Материалы получены"
    if parts:
        value = "Материалы получены: " + ", ".join(parts)
    if captions:
        value += "\nКомментарий: " + " / ".join(captions)

    return value, attachments


def build_lead_text(data, user):
    answers = data.get("answers", {})
    fields = data.get("fields", [])
    source = data.get("source", "Не указан")
    attachments = data.get("attachments", [])

    username = f"@{user.username}" if user and user.username else "username не указан"
    full_name = " ".join(filter(None, [getattr(user, "first_name", None), getattr(user, "last_name", None)])) or "имя не указано"

    lines = [
        "НОВАЯ ЗАЯВКА UNIFORMS",
        "",
        "Источник: Telegram bot",
        f"Ветка: {source}",
        f"Telegram: {username}",
        f"Имя в Telegram: {full_name}",
        f"Вложений: {len(attachments)}",
        "",
        "ОТВЕТЫ:",
    ]

    for key, question in fields:
        value = answers.get(key, "—")
        lines.append("")
        lines.append(question)
        lines.append(f"→ {value}")

    lines.extend([
        "",
        "СЛЕДУЮЩИЙ ШАГ:",
        "— ответить лично",
        "— при необходимости запросить файлы / уточнения",
        "— предложить звонок или следующий шаг по проекту",
    ])
    return "\n".join(lines)


async def start_lead(message, state: FSMContext, source: str, fields):
    await state.clear()
    await state.update_data(source=source, fields=fields, step=0, answers={}, attachments=[])
    await message.answer(f"Ок, соберу вводные.\n\n{fields[0][1]}")
    await state.set_state(LeadForm.collecting)


async def apply_lead_answer(message: Message, state: FSMContext, value: str, new_attachments=None, ack=None):
    if new_attachments is None:
        new_attachments = []

    data = await state.get_data()
    fields = data.get("fields", [])
    step = data.get("step", 0)
    answers = data.get("answers", {})
    attachments = data.get("attachments", [])

    if step >= len(fields):
        await message.answer("Заявка уже заполнена. Чтобы начать заново, нажмите /start.")
        await state.clear()
        return

    current_key, current_question = fields[step]
    answers[current_key] = value
    attachments.extend(new_attachments)
    step += 1

    await state.update_data(step=step, answers=answers, attachments=attachments)

    if step < len(fields):
        next_question = fields[step][1]
        if ack:
            await message.answer(f"{ack}\n\n{next_question}")
        else:
            await message.answer(next_question)
        return

    final_data = await state.get_data()
    lead_text = build_lead_text(final_data, message.from_user)

    if ADMIN_CHAT_ID:
        await bot.send_message(chat_id=ADMIN_CHAT_ID, text=lead_text)
        for attachment in final_data.get("attachments", []):
            try:
                await bot.forward_message(
                    chat_id=ADMIN_CHAT_ID,
                    from_chat_id=attachment["chat_id"],
                    message_id=attachment["message_id"],
                )
            except Exception:
                pass

    await message.answer(
        "Готово, заявку приняли.\n\nПосмотрим вводные и вернёмся с уточнениями или предложим следующий шаг.",
        reply_markup=kb([[button("Вернуться в меню", "menu:main")]]),
    )
    await state.clear()


async def process_media_group_after_delay(group_key: str, state: FSMContext):
    await asyncio.sleep(1.2)
    messages = MEDIA_GROUPS.pop(group_key, [])
    MEDIA_GROUP_TASKS.pop(group_key, None)

    if not messages:
        return

    first_message = messages[0]
    value, attachments = answer_from_media_group(messages)
    await apply_lead_answer(
        first_message,
        state,
        value=value,
        new_attachments=attachments,
        ack=None,
    )


# =========================
# COMMANDS
# =========================

@dp.message(CommandStart())
async def start(message: Message, state: FSMContext):
    await state.clear()
    await send_main_menu(message)


@dp.message(Command("id"))
async def get_id(message: Message):
    await message.answer(f"Ваш chat_id: {message.chat.id}")


@dp.message(Command("cancel"))
async def cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Ок, остановил текущий сценарий. Чтобы начать заново, нажмите /start.", reply_markup=main_menu_keyboard())


# =========================
# SERIES
# =========================

@dp.callback_query(F.data.startswith("series:"))
async def send_series_callback(callback: CallbackQuery):
    series_key = callback.data.split(":")[1]
    await send_presentation_series(callback.message, series_key)
    await callback.answer()


# =========================
# MENUS
# =========================

@dp.callback_query(F.data == "menu:main")
async def menu_main(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await send_main_menu(callback.message)
    await callback.answer()


@dp.callback_query(F.data == "menu:catalog")
async def menu_catalog(callback: CallbackQuery):
    await send_section_image(callback.message, SECTION_IMAGES.get("catalog"))
    await callback.message.answer(
        "Каталог UNIFORMS — это модельная база, которую можно адаптировать под проект: "
        "по материалу, цвету, посадке, деталям, брендированию и упаковке.\n\n"
        "Можно изучить весь каталог сразу или выбрать нужную категорию.",
        reply_markup=catalog_keyboard(),
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("catalog:"))
async def catalog_category(callback: CallbackQuery):
    category_key = callback.data.split(":")[1]
    category = MODEL_CATEGORIES.get(category_key)
    if not category:
        await callback.answer("Категория не найдена", show_alert=True)
        return
    await send_catalog_category_images(callback.message, category_key)
    await callback.message.answer("Что дальше?", reply_markup=catalog_category_keyboard(category_key))
    await callback.answer()


@dp.callback_query(F.data.startswith("model:"))
async def model_card(callback: CallbackQuery):
    _, category_key, item_key = callback.data.split(":")
    category = MODEL_CATEGORIES.get(category_key)
    item = category["items"].get(item_key) if category else None
    if not item:
        await callback.answer("Модель не найдена", show_alert=True)
        return
    sent = await send_catalog_item_image(callback.message, item_key, reply_markup=model_keyboard(category_key, item_key))
    if not sent:
        await callback.message.answer(item["title"], reply_markup=model_keyboard(category_key, item_key))
    await callback.answer()


@dp.callback_query(F.data == "menu:services")
async def menu_services(callback: CallbackQuery):
    await callback.message.answer(
        "Мы можем подключаться на разных этапах: от идеи и разработки модели до производства тиража, "
        "брендирования, упаковки и визуальной подачи.",
        reply_markup=services_keyboard(),
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("service:"))
async def service_card(callback: CallbackQuery):
    service_key = callback.data.split(":")[1]
    service = SERVICES.get(service_key)
    if not service:
        await callback.answer("Услуга не найдена", show_alert=True)
        return
    await callback.message.answer(f"{service['title'].upper()}\n\n{service['text']}", reply_markup=service_keyboard(service_key))
    await callback.answer()


@dp.callback_query(F.data == "menu:cases")
async def menu_cases(callback: CallbackQuery):
    await send_section_image(callback.message, SECTION_IMAGES.get("cases"))
    await callback.message.answer("Выберите кейс:", reply_markup=cases_keyboard())
    await callback.answer()


@dp.callback_query(F.data.startswith("case:"))
async def case_card(callback: CallbackQuery):
    case_key = callback.data.split(":")[1]
    case = CASES.get(case_key)
    if not case:
        await callback.answer("Кейс не найден", show_alert=True)
        return
    await callback.message.answer(f"{case['title'].upper()}\n\n{case['text']}", reply_markup=case_keyboard(case_key))
    await callback.answer()


@dp.callback_query(F.data == "menu:scenarios")
async def menu_scenarios(callback: CallbackQuery):
    await callback.message.answer(
        "Сценарии — это быстрые входы в проект. Выберите то, что ближе к вашей задаче, и бот задаст только нужные вопросы.",
        reply_markup=scenarios_keyboard(),
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("scenario:"))
async def scenario_card(callback: CallbackQuery):
    scenario_key = callback.data.split(":")[1]
    scenario = SCENARIOS.get(scenario_key)
    if not scenario:
        await callback.answer("Сценарий не найден", show_alert=True)
        return
    await callback.message.answer(f"{scenario['title'].upper()}\n\n{scenario['text']}", reply_markup=scenario_keyboard(scenario_key))
    await callback.answer()


@dp.callback_query(F.data == "lead:menu")
async def lead_menu(callback: CallbackQuery):
    await callback.message.answer("Что ближе к вашей задаче?", reply_markup=lead_menu_keyboard())
    await callback.answer()


@dp.callback_query(F.data == "menu:about")
async def menu_about(callback: CallbackQuery):
    await send_section_image(callback.message, SECTION_IMAGES.get("about"))
    await callback.message.answer(
        "Выберите раздел:",
        reply_markup=kb([
            [button("Смотреть презентацию", "series:about")],
            [button("Подход UNIFORMS", "series:approach")],
            [button("Каталог моделей", "menu:catalog")],
            [button("Услуги", "menu:services")],
            [button("Кейсы", "menu:cases")],
            [button("Оставить заявку", "lead:menu")],
            [button("← В главное меню", "menu:main")],
        ]),
    )
    await callback.answer()


@dp.callback_query(F.data == "menu:contact")
async def menu_contact(callback: CallbackQuery):
    await callback.message.answer(
        "Можно написать команде UNIFORMS напрямую.\n\n"
        "Telegram: @arsense\n"
        "Сайт: uniforms.ru\n\n"
        "Если хотите, можно также оставить заявку здесь — так мы быстрее поймём задачу до первого ответа.",
        reply_markup=kb([
            [button("Оставить заявку", "lead:menu")],
            [button("← В главное меню", "menu:main")],
        ]),
    )
    await callback.answer()


# =========================
# LEAD STARTERS
# =========================

@dp.callback_query(F.data.startswith("lead:scenario:"))
async def lead_from_scenario(callback: CallbackQuery, state: FSMContext):
    scenario_key = callback.data.split(":")[2]
    scenario = SCENARIOS.get(scenario_key)
    if not scenario:
        await callback.answer("Сценарий не найден", show_alert=True)
        return
    await start_lead(callback.message, state, source=f"Сценарии / {scenario['title']}", fields=scenario["fields"])
    await callback.answer()


@dp.callback_query(F.data.startswith("lead:category:"))
async def lead_from_category(callback: CallbackQuery, state: FSMContext):
    category_key = callback.data.split(":")[2]
    category = MODEL_CATEGORIES.get(category_key)
    if not category:
        await callback.answer("Категория не найдена", show_alert=True)
        return

    fields = [
        ("company", "Как вас зовут и какую компанию / проект вы представляете?"),
        ("category", f"Вы выбрали категорию: {category['title']}. Что хотите сделать на её основе?"),
        ("quantity", "Какой примерный тираж?"),
        ("deadline", "Есть ли желаемый срок?"),
        ("adaptation", "Что нужно адаптировать: цвет, ткань, посадку, брендирование, упаковку, другое?"),
        ("references", "Есть ли ТЗ, референсы, брендбук или фото? Можно прислать одно или несколько фото / файлов. Если материалов пока нет — напишите «пока нет»."),
        ("budget", "Есть ли ориентир по бюджету?"),
        ("contact", "Как удобнее связаться?"),
    ]

    await start_lead(
        callback.message,
        state,
        source=f"Каталог моделей / {category['title']}",
        fields=fields,
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("lead:model:"))
async def lead_from_model(callback: CallbackQuery, state: FSMContext):
    _, _, category_key, item_key = callback.data.split(":")
    category = MODEL_CATEGORIES.get(category_key)
    item = category["items"].get(item_key) if category else None
    if not item:
        await callback.answer("Модель не найдена", show_alert=True)
        return
    fields = [
        ("company", "Как вас зовут и какую компанию / проект вы представляете?"),
        ("model", f"Вы выбрали модель: {item['title']}. Что хотите сделать на её основе?"),
        ("quantity", "Какой примерный тираж?"),
        ("deadline", "Есть ли желаемый срок?"),
        ("adaptation", "Что нужно адаптировать: цвет, ткань, посадку, брендирование, упаковку, другое?"),
        ("references", "Есть ли ТЗ, референсы, брендбук или фото? Можно прислать одно или несколько фото / файлов. Если материалов пока нет — напишите «пока нет»."),
        ("budget", "Есть ли ориентир по бюджету?"),
        ("contact", "Как удобнее связаться?"),
    ]
    await start_lead(callback.message, state, source=f"Каталог моделей / {item['title']}", fields=fields)
    await callback.answer()


@dp.callback_query(F.data.startswith("lead:service:"))
async def lead_from_service(callback: CallbackQuery, state: FSMContext):
    service_key = callback.data.split(":")[2]
    service = SERVICES.get(service_key)
    if not service:
        await callback.answer("Услуга не найдена", show_alert=True)
        return
    fields = [
        ("company", "Как вас зовут и какую компанию / проект вы представляете?"),
        ("service", f"Вы выбрали услугу: {service['title']}. Опишите задачу в двух-трёх предложениях."),
        ("stage", "На каком этапе сейчас проект: идея, ТЗ, образец, расчёт, производство, другое?"),
        ("quantity", "Есть ли примерный тираж?"),
        ("deadline", "Есть ли желаемый срок?"),
        ("materials", "Есть ли ТЗ, референсы, брендбук или фото? Можно прислать одно или несколько фото / файлов. Если материалов пока нет — напишите «пока нет»."),
        ("budget", "Есть ли ориентир по бюджету?"),
        ("contact", "Как удобнее связаться?"),
    ]
    await start_lead(callback.message, state, source=f"Услуги / {service['title']}", fields=fields)
    await callback.answer()


@dp.callback_query(F.data.startswith("lead:case:"))
async def lead_from_case(callback: CallbackQuery, state: FSMContext):
    case_key = callback.data.split(":")[2]
    case = CASES.get(case_key)
    if not case:
        await callback.answer("Кейс не найден", show_alert=True)
        return
    fields = [
        ("company", "Как вас зовут и какую компанию / проект вы представляете?"),
        ("case_reference", f"Вы выбрали кейс: {case['title']}. Что в нём ближе всего к вашей задаче?"),
        ("task", "Что хотите сделать?"),
        ("quantity", "Какой примерный тираж?"),
        ("deadline", "Есть ли желаемый срок?"),
        ("references", "Есть ли ТЗ, брендбук, референсы или фото? Можно прислать одно или несколько фото / файлов. Если материалов пока нет — напишите «пока нет»."),
        ("budget", "Есть ли ориентир по бюджету?"),
        ("contact", "Как удобнее связаться?"),
    ]
    await start_lead(callback.message, state, source=f"Кейсы / {case['title']}", fields=fields)
    await callback.answer()


@dp.callback_query(F.data.startswith("lead:general:"))
async def lead_from_general(callback: CallbackQuery, state: FSMContext):
    option_key = callback.data.split(":")[2]
    option = GENERAL_LEAD_OPTIONS.get(option_key)
    if not option:
        await callback.answer("Вариант не найден", show_alert=True)
        return
    if "scenario" in option:
        scenario = SCENARIOS[option["scenario"]]
        fields = scenario["fields"]
    else:
        fields = option["fields"]
    await start_lead(callback.message, state, source=f"Оставить заявку / {option['title']}", fields=fields)
    await callback.answer()


# =========================
# LEAD COLLECTING
# =========================

@dp.message(LeadForm.collecting)
async def collect_lead_answer(message: Message, state: FSMContext):
    if message.media_group_id:
        group_key = f"{message.chat.id}:{message.media_group_id}"
        MEDIA_GROUPS.setdefault(group_key, []).append(message)

        old_task = MEDIA_GROUP_TASKS.get(group_key)
        if old_task:
            old_task.cancel()

        MEDIA_GROUP_TASKS[group_key] = asyncio.create_task(process_media_group_after_delay(group_key, state))
        return

    value, attachments = answer_from_message(message)
    await apply_lead_answer(message, state, value=value, new_attachments=attachments, ack=None)


# =========================
# FALLBACK
# =========================

@dp.message()
async def fallback(message: Message):
    await message.answer("Нажмите /start, чтобы открыть меню UNIFORMS ASS.")


# =========================
# RUN
# =========================

async def main():
    print("UNIFORMS ASS BOT STARTED")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
