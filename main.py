import asyncio
import datetime
from zoneinfo import ZoneInfo
import discord
from discord.ext import commands, tasks
import logging
from dotenv import load_dotenv
import os

load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')

ROLE_IDS = [1442391284508528660, 1372455418319732926, 1372405444928213093, 745153619313033266, 1442391699505680494]
            # [BuildManager/Engineering, Usability, Leads, Testing/Owner, readme checker Ramsey]
IGNORE_USER_IDS = [622934594609610752, 692108700705620100] 
            # Ignore ROHIT, Kristine for standups
IGNORE_USER_IDS2 = [692108700705620100, 443221336307793920, 759257305799458857] 
            # Lab Lead Ask Ignore Kristine, Violet, Perry
COLEAD_IDS = [[558457237924741130, 305785831313113099],[5138845987253780480,225116375532830721]]
            # CJ, Juan only need 1 response for standup - Adalyn/Nicole art lead
CHANNEL_IDS = [1372406245251747941, 1379920251374014524, 1440840874685763736, 1374460615694745611]
            # [#builds, #main, #bot-testing, #leads] 
TESTING_IDS = [180895908416847872, 254224924158328832]
            # Tyler, Towhid IDs for using testing commands

TZ = ZoneInfo("America/Los_Angeles")
# Build Reminder
REMINDER_DAY = 5     # Saturday (Mon=0, Tue=1, Wed=2, Thur=3, Fri=4, Sat=5, Sun=6)
REMINDER_HOUR = 15   # 0-23
REMINDER_MINUTE = 00 # 0-59
BUILD_WAIT = 5*60*60 # 5 hours

handler = logging.FileHandler(filename='discord.log', encoding='utf-8', mode='w')
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents)

def parse_time(timestr: str) -> int:
        units = {"s": 1, "m": 60, "min":60, "h": 60*60, "d": 60*60*24, "w": 60*60*24*7}
        try:
            total_time = 0
            time_list = timestr.split() 
            for time in time_list:
                total_time += int(units[time[-1]]) * int(time[:-1])
            return total_time
        except (KeyError, ValueError):
            raise commands.BadArgument("Time must end with s, m, min, h, d, w (e.g. 10s, 5m, 1h)")
        
@bot.command()
async def remind(ctx, message_id: int, *, time: str):  #!remind [message_id] 12h 30m
    print(f"[{datetime.datetime.now().astimezone()}] Starting reminder for message: {message_id}")
    delay = parse_time(time)
    try: 
        msg = await ctx.channel.fetch_message(message_id)
    except discord.NotFound:
        await ctx("Can't find a message with that ID in this channel.")
        return
    
    remind_date = datetime.datetime.now(TZ) + datetime.timedelta(seconds = delay)
    await ctx.send(f'⏳ Confirmed. Will send a copy of that message at {remind_date.strftime("%H:%M %p")}')

    files = [await attachment.to_file() for attachment in msg.attachments]
    mentions = msg.mentions #list of users mentioned in original message
    allowed_mentions = discord.AllowedMentions(users=mentions) 

    # Wait
    await asyncio.sleep(delay)
    # Resend message content
    await ctx.send(f"📋 Reminder of message from {msg.author.mention}:\n{msg.content}", files=files, allowed_mentions=allowed_mentions)
    # Embeds if any
    for embed in msg.embeds:
        await ctx.send(embed=embed)

@bot.event
async def on_ready():
    print(f'{bot.user.name} has connected to Discord!')
    # if not build_reminder.is_running():
    #     build_reminder.start()
    #     print("Build reminder started")
bot.run(TOKEN, log_handler=handler, log_level=logging.DEBUG)
