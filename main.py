#!/usr/bin/env python3
import time
import audio
import logging
import nhl_api
import rendering
import display
from pathlib import Path
from datetime import date, datetime

base_dir = Path(__file__).resolve().parent

def main():
    bos_score = None
    schedule_refresh = True
    while True:
        try:
            if schedule_refresh:
                weekly_schedule = nhl_api.get_weekly_schedule(date.today().isoformat())
            game_id = weekly_schedule.get("id")
            display_state = nhl_api.get_display_state(weekly_schedule.get("gameState"))
            display_data = nhl_api.get_display_data(weekly_schedule, display_state, game_id)
            poll_rate = nhl_api.get_poll_rate(display_state, weekly_schedule)
            frame = rendering.generate(display_state, display_data)
            frame.save(base_dir / "scoreboard.png")
            display.dispaly_frame(frame)
            live_score = audio.get_bos_score(display_data, display_state)
            bos_score = audio.play_goal_horn(live_score, bos_score)
            print(f'Displaying: {display_state} state')
            print(f'Polling every: {poll_rate} seconds')
            print(f'Current Time: {datetime.strftime(datetime.now(),"%I:%M:%S")}')
            time.sleep(poll_rate)
            schedule_refresh = nhl_api.get_schedule_refresh(display_state, display_data)
        except Exception as e:
            logging.exception(f"Scoreboard error: {e}")
            time.sleep(5)
            schedule_refresh = True
if __name__ == '__main__':
    main()
