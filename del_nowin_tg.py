import asyncio

from aiogram import Bot, Dispatcher

from aiogram.client.default import DefaultBotProperties
from aiogram.types import Message
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.exceptions import TelegramBadRequest

TOKEN = ""

HELLO_MSG = "Hello everyone! I'm your new bot for delete shit with no win emoji,\n" \
            "DON'T FORGET ADD ME TO ADMINS FOR DELETE MSGS!!!!"

temp_db = {}
ROULETTE_VALUE = {"1":"BAR", "64":"777", "43":"LIMONS","22":"GRAPES"}
dp = Dispatcher()


@dp.message(CommandStart())
async def command_start_handler(message: Message) -> None:
    await message.answer(HELLO_MSG)


def increment_attempts_and_get(chatid: int, peerid: int, smile: str, need_clear: bool = False) -> int:
    #"""Value of the dice, 1-6 for '🎲', '🎯' and '🎳' base emoji, 1-5 for '🏀' and '⚽' base emoji, 1-64 for '🎰' base emoji"""
    times = 0
    chat_bd = temp_db.get(chatid, {})
    if chat_bd != {}:
        user_info = chat_bd.get(peerid, {})
        if user_info != {}:
            times = user_info.get(smile, 0)
            if times == 0:
                user_info[smile] = 1
            else:
                user_info[smile] += 1
            if need_clear:
                user_info[smile] = 0
        else:
            temp_db[chatid][peerid] = {smile:1}
    else:
        temp_db[chatid] = {peerid:{smile:1}}
    return times + 1

def check_win(smile: str, value: int) -> tuple[bool, str]:
    if smile == "🎰":
        if str(value) in ROULETTE_VALUE.keys():
            win = ROULETTE_VALUE[str(value)]
            return True, win
        else:
            return False, ""
    elif smile in ['🎲', '🎯', '🎳']:
        if value == 6:
            return True, "GOAL"
        else:
            return False, ""
    elif smile in ['🏀', '⚽']:
        if value == 5:
            return True, "GOAL"
        else:
            return False, ""
    return False, "not found"

@dp.message()
async def every_msg(msg: Message, bot: Bot) -> None:
    if hasattr(msg, "from_user") is False:
        return
    if hasattr(msg, "new_chat_member") is True:
        return await bot.send_message(msg.chat.id, HELLO_MSG)
    if hasattr(msg, "dice"):
        if msg.dice is None:
            return
    if not msg.forward_origin is None:
        return
    
    peerid = msg.from_user.id
    user_name = f"(@{msg.from_user.username})" if msg.from_user.username else ""
    user_first_name = msg.from_user.first_name

    emoji = msg.dice.emoji
    dice_value = msg.dice.value
    is_win, win = check_win(emoji, dice_value)
    if is_win:
        times = increment_attempts_and_get(msg.chat.id, peerid, emoji, True)
        text = f"{user_first_name} {user_name} won the {win} on your {times}th try!"
        await asyncio.sleep(5)
        await bot.send_message(msg.chat.id, text)
    elif win == "not found": # unknown emoji
        return
    else:
        times = increment_attempts_and_get(msg.chat.id, peerid, emoji)
        try:
            await asyncio.sleep(15)
            await bot.delete_message(msg.chat.id, msg.message_id)
        except TelegramBadRequest:
            await bot.send_message(msg.chat.id, "I can't delete messages here, sorry!")


async def main() -> None:
    bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    await dp.start_polling(bot, skip_updates=True)


if __name__ == "__main__":
    asyncio.run(main())
