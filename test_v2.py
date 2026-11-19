#!/usr/bin/env python3

import os
import time
import subprocess
from pathlib import Path
from nhlpy import NHLClient
from zoneinfo import ZoneInfo
from PIL import Image, ImageDraw, ImageFont
from rgbmatrix import RGBMatrix, RGBMatrixOptions
from datetime import date, datetime, timezone, timedelta

client = NHLClient()
screen_width = 128
screen_height = 64
font_size = 10
font_name = "/usr/share/fonts/truetype/msttcorefonts/Arial.ttf"
font_fill = "white"
base_dir = Path(__file__).resolve().parent
logo_dir = base_dir / "logo"

options = RGBMatrixOptions()
options.rows = 64
options.cols = 128
options.chain_length = 1
options.parallel = 1
options.row_address_type = 0
options.led_rgb_sequence = "BGR"
options.hardware_mapping = "regular"
options.gpio_slowdown = 4
options.multiplexing = 0
options.brightness = 50
options.disable_hardware_pulsing = True
options.drop_privileges = False
matrix = RGBMatrix(options=options)

def get_schedule_refresh(display_state, display_data):
    if display_state == "LIVE":
        return display_data['game_state'] not in ["LIVE","CRIT"]
    else:
        return True
def get_display_state(game_state):
    display_lookup = {
        "FUT":"OFF",
        "PRE":"PRE",
        "LIVE":"LIVE",
        "CRIT":"LIVE",
        "FINAL":"POST",
        "OFF":"POST",
        "OVER":"POST"
    }
    return display_lookup[game_state]

def get_display_data(weekly_schedule, display_state, game_id):
    if display_state == "LIVE":
        play_by_play = client.game_center.play_by_play(game_id=game_id)
        print("play_by_play")
        period_switcher = {
            1:'1st Intermission' if play_by_play['clock']['inIntermission'] else '1st Period',
            2:'2nd Intermission' if play_by_play['clock']['inIntermission'] else '2nd Period',
            3:'3rd Intermission' if play_by_play['clock']['inIntermission'] else '3rd Period',
            4:'Overtime',
            "SO":'Shootout'
        }
        live_data = {
            "away_team":play_by_play['awayTeam']['abbrev'],
            "home_team":play_by_play['homeTeam']['abbrev'],
            "away_team_score":str(play_by_play['awayTeam']['score']),
            "home_team_score":str(play_by_play['homeTeam']['score']),
            "period": period_switcher.get(play_by_play['periodDescriptor']['number']),
            "game_clock":play_by_play['clock']['timeRemaining'],
            "game_state":play_by_play['gameState']
        }
        return live_data
    elif display_state in ["OFF","PRE"]:
        game_time_unformat = weekly_schedule['startTimeUTC']
        game_utc = datetime.strptime(game_time_unformat, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=ZoneInfo("UTC"))
        game_est = game_utc.astimezone(ZoneInfo("America/New_York"))
        game_time = str(game_est.strftime("%I:%M %p"))
        game_date = game_est.strftime("%A")
        off_data = {
            "away_team":weekly_schedule['awayTeam']['abbrev'],
            "home_team":weekly_schedule['homeTeam']['abbrev'],
            "game_date":"Today" if datetime.strftime(game_est, "%Y-%m-%d") == datetime.strftime(datetime.now(),"%Y-%m-%d") else game_date,
            "start_time":game_time,
            "venue":weekly_schedule['venue']['default']
        }
        return off_data
    elif display_state =="POST":
        boxscore = client.game_center.boxscore(game_id=game_id)
        off_data = {
            "away_team":weekly_schedule['awayTeam']['abbrev'],
            "home_team":weekly_schedule['homeTeam']['abbrev'],
            "away_team_score":boxscore['awayTeam']['score'],
            "home_team_score":boxscore['homeTeam']['score'],
        }
        return off_data

def get_poll_rate(display_state, weekly_schedule):
    game_start = datetime.strptime(weekly_schedule['startTimeUTC'], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    time_now = datetime.now(timezone.utc)
    if display_state == "POST":
        time_now = datetime.now()
        next_midnight = datetime.combine(
                time_now.date() + timedelta(days=1),
                datetime.min.time()
        )
        long_sleep_time = min(10800,int((next_midnight - time_now).total_seconds()))
        long_sleep = long_sleep_time > 0
    else:
        long_sleep_time = min(10800,int((game_start - time_now).total_seconds() - 3600))
        long_sleep = long_sleep_time > 0

    poll_lookup = {
        "OFF":long_sleep_time if long_sleep else 60,
        "PRE":30,
        "LIVE":5,
        "POST":long_sleep_time if long_sleep else 60
    }
    return poll_lookup[display_state]
def display(display_state, display_data):
    image = Image.new("RGB", (screen_width, screen_height), "black")
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype(font_name, font_size)
    font_small = ImageFont.truetype(font_name, 8)
    font_big = ImageFont.truetype(font_name,12)

    away_team = display_data.get("away_team")
    home_team = display_data.get("home_team")
    away_logo_path = logo_dir / f"{away_team}.png"
    home_logo_path = logo_dir / f"{home_team}.png"
    away_logo = Image.open(away_logo_path).convert("RGBA")
    home_logo = Image.open(home_logo_path).convert("RGBA")

    if display_state in ["LIVE","CRIT"]:
        draw.text(
            (20,5),
            display_data.get("away_team"),
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (108,5),
            display_data.get("home_team"),
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (20,55),
            display_data.get("away_team_score"),
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (108,55),
            display_data.get("home_team_score"),
            font=font,
            fill=font_fill,
            anchor='mm'
        )
        draw.text(
            (64,20),
            display_data.get("period"),
            font=font_small,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (64,32),
            display_data.get('game_clock'),
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        image.paste(away_logo, (20 - away_logo.width // 2,32 - away_logo.height // 2), away_logo)
        image.paste(home_logo, (108 - home_logo.width // 2, 32 - home_logo.height // 2), home_logo)
        image.save(base_dir / "scoreboard.png")
        matrix.SetImage(image.convert("RGB"))
        print(f'Game Clock: {display_data.get("game_clock")}')
    elif display_state == "OFF":
        draw.text(
            (20,10),
            display_data.get("away_team"),
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (64,35),
            "VS",
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (108,10),
            display_data.get("home_team"),
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (64,58),
            display_data['venue'],
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (64,10),
            display_data.get("game_date"),
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (64,20),
            display_data.get("start_time"),
            font=font_small,
            fill=font_fill,
            anchor="mm"
        )
        image.paste(away_logo,(20 - away_logo.width // 2,32 - away_logo.height // 2),away_logo)
        image.paste(home_logo,(108 - home_logo.width // 2,32 - home_logo.height // 2),home_logo)
        image.save(base_dir / "scoreboard.png")
        matrix.SetImage(image.convert("RGB"))
    elif display_state == "PRE":
        draw.text(
            (20,10),
            display_data.get("away_team"),
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (64,35),
            "VS",
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (108,10),
            display_data.get("home_team"),
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (64,58),
            display_data['venue'],
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (64,8),
            "Starting",
            font=font_small,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (64,14),
            "Soon",
            font=font_small,
            fill=font_fill,
            anchor='mm'
        )
        draw.text(
            (64,20),
            display_data.get("start_time"),
            font=font_small,
            fill=font_fill,
            anchor="mm"
        )
        image.paste(away_logo,(20 - away_logo.width // 2,32 - away_logo.height // 2),away_logo)
        image.paste(home_logo,(108 - home_logo.width // 2,32 - home_logo.height//2),home_logo)
        image.save(base_dir / "scoreboard.png")
        matrix.SetImage(image.convert("RGB"))
    elif display_state == "POST":
        draw.text(
            (20,10),
            display_data.get("away_team"),
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (108,10),
            display_data.get("home_team"),
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (64,25),
            "Final Score",
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (20,55),
            str(display_data.get("away_team_score")),
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (108,55),
            str(display_data.get("home_team_score")),
            font=font,
            fill=font_fill,
            anchor='mm'
        )
        image.paste(away_logo,(20 - away_logo.width // 2,32 - away_logo.height // 2),away_logo)
        image.paste(home_logo,(108 - home_logo.width // 2,32 - home_logo.height // 2),home_logo)
        image.save(base_dir / "scoreboard.png")
        matrix.SetImage(image.convert("RGB"))

def get_bos_score(live_data, display_state):
    if display_state != "LIVE":
        return None
    if live_data["home_team"] == "BOS":
        return live_data["home_team_score"]
    else:
        return live_data["away_team_score"]
def play_goal_horn(live_score, bos_score):
    if live_score is None:
        return None
    print(f"current score: {live_score}, previous score: {bos_score}")
    current_score = live_score
    if bos_score is not None and int(current_score) > int(bos_score):
        print("Bruins Goal")
        subprocess.Popen(["pw-play", str(base_dir / "BOS_Goal_Horn.mp3")], env={**os.environ,"XDG_RUNTIME_DIR": "/run/user/1000"})
    return current_score


def main():
    bos_score = None
    schedule_refresh = True
    while True:
        try:
            if schedule_refresh:
                weekly_schedule = client.schedule.team_weekly_schedule(team_abbr="BOS",date=date.today().isoformat())[0]
            game_id = weekly_schedule.get("id")
            display_state = get_display_state(weekly_schedule.get("gameState"))
            display_data = get_display_data(weekly_schedule, display_state, game_id)
            poll_rate = get_poll_rate(display_state, weekly_schedule)
            display(display_state, display_data)
            live_score = get_bos_score(display_data, display_state)
            bos_score = play_goal_horn(live_score, bos_score)
            print(f'Displaying: {display_state} state')
            print(f'Polling every: {poll_rate} seconds')
            print(f'Current Time: {datetime.strftime(datetime.now(),"%I:%M:%S")}')
            time.sleep(poll_rate)
            schedule_refresh = get_schedule_refresh(display_state, display_data)
        except Exception as e:
            print(f"Scoreboard error: {e}")
            time.sleep(5)
if __name__ == '__main__':
    main()
