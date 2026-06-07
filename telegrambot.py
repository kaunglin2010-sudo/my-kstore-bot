import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage

# API_TOKEN ကို သတိပြုပါ
API_TOKEN = '8996585589:AAHCj9wQVOXKxnnEoS_JsGDAm-KNULLyakY'
ADMIN_GROUP_ID = -1003831909839

db = {
    "coin_price": 10000, 
    "total_cost": 0, 
    "total_profit": 0, 
    "is_open": False, 
    "admin_user": "@Kadminxdm",
    "profit_percent": 0.03,
    "kpay_number": "09783034740",
    "kpay_name": "Han Win Aung"
}

bot = Bot(token=API_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

packages = [
    {"name": "55 dia", "sc": 40.0}, {"name": "86 dia", "sc": 62.5},
    {"name": "172 dia", "sc": 125.0}, {"name": "165 dia", "sc": 119.9},
    {"name": "257 dia", "sc": 186.7}, {"name": "275 dia", "sc": 197.5},
    {"name": "565 dia", "sc": 405.0}, {"name": "706 dia", "sc": 500.0},
    {"name": "2195 dia", "sc": 1500.0}, {"name": "3688 dia", "sc": 2500.0},
    {"name": "5532 dia", "sc": 3750.0}, {"name": "9288 dia", "sc": 6250.0},
    {"name": "Weekly Pass", "sc": 80.0},
]

class OrderForm(StatesGroup):
    waiting_for_ids = State()
    confirming = State()
    waiting_for_slip = State()

def calculate_price(sc):
    cost = (sc / 1000) * db["coin_price"]
    price = cost + (cost * db["profit_percent"])
    return round(price / 10) * 10

def get_main_menu():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="💎 Diamond ဝယ်ယူရန်")],
        [KeyboardButton(text="📞 Admin သို့ဆက်သွယ်ရန်")]
    ], resize_keyboard=True)

@dp.message(F.text == "📞 Admin သို့ဆက်သွယ်ရန်")
async def contact_admin(message: Message):
    await message.answer(f"📞 အကူအညီလိုအပ်ပါက Admin ထံ တိုက်ရိုက်ဆက်သွယ်နိုင်ပါသည်။\n\nAdmin: {db['admin_user']}")

@dp.message(Command("start"))
async def cmd_start(message: Message):
    if message.chat.type == "channel": return
    if message.chat.id == ADMIN_GROUP_ID:
        await message.answer("🛠 *Admin Panel*", parse_mode="Markdown")
    else:
        if not db["is_open"]:
            await message.answer("❌ *ဆိုင်ပိတ်ထားပါသည်*\n\nလက်ရှိတွင် အရောင်းဆိုင်ပိတ်ထားပါသည်။", parse_mode="Markdown")
            return
        await message.answer("✨ *မင်္ဂလာပါ!*\nကျွန်ုပ်တို့၏ Diamond အရောင်းဆိုင်သို့ ကြိုဆိုပါသည်။", reply_markup=get_main_menu(), parse_mode="Markdown")

@dp.message(Command("info"))
async def show_info(message: Message):
    if message.chat.id != ADMIN_GROUP_ID: return
    info_text = (f"📊 *ဆိုင်၏ အချက်အလက်များ*\n\n"
                 f"💰 လက်ရှိ Coin ဈေးနှုန်း: `{db['coin_price']:,} ကျပ်`\n"
                 f"📈 အမြတ်ရာခိုင်နှုန်း: `{int(db['profit_percent']*100)}%`\n\n"
                 f"🛒 စုစုပေါင်းရောင်းရငွေ (Cost): `{db['total_cost']:,} ကျပ်`\n"
                 f"💸 စုစုပေါင်းအမြတ် (Profit): `{db['total_profit']:,} ကျပ်`\n\n"
                 f"🏦 *Kpay Name:* `{db['kpay_name']}`\n"
                 f"📱 *Kpay phone:* `{db['kpay_number']}`")
    await message.answer(info_text, parse_mode="Markdown")

@dp.message(Command("setprofit"))
async def set_profit(message: Message):
    if message.chat.id != ADMIN_GROUP_ID: return
    args = message.text.split()
    if len(args) > 1:
        try:
            percent = float(args[1]) / 100
            db["profit_percent"] = percent
            await message.answer(f"✅ *အမြတ်ရာခိုင်နှုန်းကို {args[1]}% သို့ ပြောင်းလဲလိုက်ပါပြီ။*", parse_mode="Markdown")
        except ValueError:
            await message.answer("⚠️ *ကျေးဇူးပြု၍ ဂဏန်းဖြင့်သာ ထည့်သွင်းပေးပါ။ (ဥပမာ: /setprofit 3)*", parse_mode="Markdown")

@dp.message(Command("setcoin"))
async def set_coin(message: Message):
    if message.chat.id != ADMIN_GROUP_ID: return
    args = message.text.split()
    if len(args) > 1:
        db["coin_price"] = int(args[1])
        db["is_open"] = True
        await message.answer(f"✅ *Smile Coin ဈေး: `{args[1]}` | ဆိုင်ကို ဖွင့်လိုက်ပါပြီ။*", parse_mode="Markdown")

@dp.message(Command("close"))
async def close_shop(message: Message):
    if message.chat.id != ADMIN_GROUP_ID: return
    db["is_open"] = False
    await message.answer("❌ *ဆိုင်ကို ပိတ်လိုက်ပါပြီ။*", parse_mode="Markdown")

@dp.message(Command("profitclear"))
async def clear_profit(message: Message):
    if message.chat.id != ADMIN_GROUP_ID: return
    db["total_cost"] = 0
    db["total_profit"] = 0
    await message.answer("✅ *မှတ်တမ်းအားလုံးကို ရှင်းလင်းလိုက်ပါပြီ။*", parse_mode="Markdown")

@dp.message(Command("setkpay"))
async def set_kpay_number(message: Message):
    if message.chat.id != ADMIN_GROUP_ID: return
    args = message.text.split()
    if len(args) > 1:
        db["kpay_number"] = args[1]
        await message.answer(f"✅ *Kpay phone ကို `{args[1]}` သို့ ပြောင်းလဲလိုက်ပါပြီ။*", parse_mode="Markdown")

@dp.message(Command("setkpayname"))
async def set_kpay_name(message: Message):
    if message.chat.id != ADMIN_GROUP_ID: return
    name = message.text.replace("/setkpayname ", "", 1)
    if name:
        db["kpay_name"] = name
        await message.answer(f"✅ *Kpay Name ကို `{name}` သို့ ပြောင်းလဲလိုက်ပါပြီ။*", parse_mode="Markdown")

@dp.message(F.text == "💎 Diamond ဝယ်ယူရန်")
async def show_packages(message: Message):
    if not db["is_open"]:
        await message.answer("❌ *ဆိုင်ပိတ်ထားပါသည်*", parse_mode="Markdown")
        return
    btns = [[InlineKeyboardButton(text=f"{p['name']} | {calculate_price(p['sc']):,} ကျပ်", callback_data=f"pkg_{p['name']}")] for p in packages]
    await message.answer("💎 *ရွေးချယ်နိုင်သော Package များ:*", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(inline_keyboard=btns))

@dp.callback_query(F.data.startswith("pkg_"))
async def select_pkg(callback: types.CallbackQuery, state: FSMContext):
    pkg_name = callback.data.split("_")[1]
    await state.update_data(pkg=pkg_name)
    await callback.message.answer("🎮 *Mobile Legend*\n\nInGame ID နဲ့ Zone ID ကိုပို့ပေးပါ \n\n>> Example: 89899989 (1234) << 💎", parse_mode="Markdown")
    await state.set_state(OrderForm.waiting_for_ids)

@dp.message(OrderForm.waiting_for_ids)
async def get_ids(message: Message, state: FSMContext):
    text = message.text.replace('(', '').replace(')', '')
    ids = text.split()
    if len(ids) < 2:
        await message.answer("⚠️ *ID နှင့် Zone ID ကို နေရာခြားပြီး နှစ်ခုလုံး ပို့ပေးပါ။*", parse_mode="Markdown")
        return
    await state.update_data(game_id=ids[0], zone_id=ids[1])
    data = await state.get_data()
    pkg_info = next(i for i in packages if i["name"] == data.get('pkg', ''))
    
    confirm_text = (f"⚠️ *အော်ဒါ အတည်ပြုရန်*\n\n"
                    f"🆔 ID: `{ids[0]}`\n🔢 Zone: `{ids[1]}`\n\n"
                    f"💰 *ငွေလွှဲရန် ပမာဏ:* `{calculate_price(pkg_info['sc']):,} ကျပ်`\n\n"
                    f"🏦 *Payment method:* `Kpay`\n"
                    f"👤 *Kpay Name:* `{db['kpay_name']}`\n"
                    f"📞 *Kpay phone:* `{db['kpay_number']}`\n\n"
                    f"✅ *မှန်ပါသည်* ကိုနှိပ်ပြီး ပြေစာပုံပို့ပါ။")
                    
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="✅ မှန်ပါသည်", callback_data="confirm_yes")]])
    await message.answer(confirm_text, parse_mode="Markdown", reply_markup=kb)
    await state.set_state(OrderForm.confirming)

@dp.callback_query(F.data == "confirm_yes")
async def confirm_yes(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.answer("📸 *ငွေလွှဲပြေစာ ပုံကို ပို့ပေးပါ။*", parse_mode="Markdown")
    await state.set_state(OrderForm.waiting_for_slip)

@dp.message(OrderForm.waiting_for_slip, F.photo)
async def handle_slip(message: Message, state: FSMContext):
    data = await state.get_data()
    pkg_info = next(i for i in packages if i["name"] == data['pkg'])
    cost = (pkg_info['sc'] / 1000) * db["coin_price"]
    profit = calculate_price(pkg_info['sc']) - cost
    
    kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✅ Done", callback_data=f"done_{message.from_user.id}_{round(cost)}_{round(profit)}"),
        InlineKeyboardButton(text="❌ Reject", callback_data=f"reject_{message.from_user.id}")
    ]])
    
    admin_text = (f"🚨 *အော်ဒါအသစ်*\n\n👤 ဝယ်ယူသူ: [{message.from_user.full_name}](tg://user?id={message.from_user.id})\n"
                  f"💎 ပမာဏ: {data['pkg']}\n🆔 ID: `{data['game_id']}`\n🔢 Zone: `{data['zone_id']}`\n"
                  f"-------------------\n💰 အရင်း: {round(cost):,} | 📈 အမြတ်: {round(profit):,}")
    
    await bot.send_photo(chat_id=ADMIN_GROUP_ID, photo=message.photo[-1].file_id, caption=admin_text, reply_markup=kb, parse_mode="Markdown")
    await message.answer("✅ *အော်ဒါတင်ခြင်း အောင်မြင်ပါသည်။ Admin စစ်ဆေးနေပါသည်*", parse_mode="Markdown")
    await state.clear()

@dp.callback_query(F.data.startswith(("done_", "reject_")))
async def admin_response(callback: types.CallbackQuery):
    if callback.message.chat.id != ADMIN_GROUP_ID: return
    action = callback.data.split("_")[0]
    user_id = callback.data.split("_")[1]
    
    if action == "done":
        parts = callback.data.split("_")
        db["total_cost"] += int(parts[2])
        db["total_profit"] += int(parts[3])
        await bot.send_message(user_id, "✅ *Diamond လေးဖြည့်သွင်းပီးပါပြီ။ ဝယ်ယူအားပေးမှုကို အထူးကျေးဇူးတင်ပါတယ်။ နောက်လဲလာအားပေးပါဦး။*", parse_mode="Markdown")
        await callback.message.edit_caption(caption=callback.message.caption + "\n\n✅ Done", reply_markup=None)
    else:
        await bot.send_message(user_id, f"❌ *စိတ်မကောင်းပါဘူး သင်၏ အော်ဒါ မအောင်မြင်ပါ။ ထပ်မံသိရှိလိုပါက Admin ထံဆက်သွယ်နိုင်ပါသည်။*", parse_mode="Markdown")
        await callback.message.edit_caption(caption=callback.message.caption + "\n\n❌ Rejected", reply_markup=None)

async def main():
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())