from nhlpy import NHLClient
client = NHLClient()

def test(game_id,live_score,known_goal_ids):
    goals = [
        play for play in client.game_center.play_by_play(game_id=game_id)["plays"]
        if play["typeDescKey"] == "goal"
        and play.get("details", {}).get("eventOwnerTeamId") == 6
    ]
    current_goal_ids = {goal["eventId"] for goal in goals}
    new_goals = current_goal_ids - known_goal_ids

    if new_goals:
        print(f"Play-by-play reports goal! {new_goals}")
        print(f"Bruins score from score element {live_score}")
    known_goal_ids.update(current_goal_ids)
    return known_goal_ids