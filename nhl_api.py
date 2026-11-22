from nhlpy import NHLClient
from zoneinfo import ZoneInfo
from datetime import date, datetime, timezone, timedelta
client = NHLClient()

def get_weekly_schedule(date):
    return client.schedule.team_weekly_schedule(team_abbr="BOS",date=date)[0]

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

def get_schedule_refresh(display_state, display_data):
    if display_state == "LIVE":
        return display_data['game_state'] not in ["LIVE","CRIT"]
    else:
        return True

def get_display_data(weekly_schedule, display_state, game_id):
    if display_state == "LIVE":
        boxscore = client.game_center.play_by_play(game_id=game_id)
        period_switcher = {
            1:'1st Intermission' if boxscore['clock']['inIntermission'] else '1st Period',
            2:'2nd Intermission' if boxscore['clock']['inIntermission'] else '2nd Period',
            3:'3rd Intermission' if boxscore['clock']['inIntermission'] else '3rd Period',
            4:'Overtime',
            "SO":'Shootout'
        }
        live_data = {
            "away_team":boxscore['awayTeam']['abbrev'],
            "home_team":boxscore['homeTeam']['abbrev'],
            "away_team_score":str(boxscore['awayTeam']['score']),
            "home_team_score":str(boxscore['homeTeam']['score']),
            "period": period_switcher.get(boxscore['periodDescriptor']['number']),
            "game_clock":boxscore['clock']['timeRemaining'],
            "game_state":boxscore['gameState']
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
        "LIVE":10,
        "POST":long_sleep_time if long_sleep else 60
    }
    return poll_lookup[display_state]