import subprocess
import os
from pathlib import Path

base_dir = Path(__file__).resolve().parent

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
def bruins_win(game_state, live_data):
    if game_state == "POST":
        if live_data["home_team"] == "BOS":
            if int(live_data["home_team_score"]) > int(live_data["away_team_score"]):
                subprocess.Popen(["pw-play", str(base_dir / "dirty_water.mp3")], env={**os.environ,"XDG_RUNTIME_DIR": "/run/user/1000"})
                return True
        elif live_data["away_team"] == "BOS":
            if int(live_data["away_team_score"]) > int(live_data["home_team_score"]):
                subprocess.Popen(["pw-play", str(base_dir / "dirty_water.mp3")], env={**os.environ,"XDG_RUNTIME_DIR": "/run/user/1000"})
                return True
    return False
        

    