from utils import (
    slugify
)

import requests
import time

def return_entries(
    client = None,
    api_urls_matchweek = None,
    api_urls_momentum = None,
    api_urls_stats = None,
    match_ids_raw = None,
    home_away_dict_match_id = None,
    match_id_datetime = None,
    mode = "matchweek"
):

    if client is None:
        raise ValueError("client is invalid")
    
    if mode not in ['matchweek', 'momentum', 'stats']:
        raise ValueError(f"Mode {mode} is invalid")

    if match_ids_raw is None:
            match_ids_raw = []
    
    if home_away_dict_match_id is None:
        home_away_dict_match_id = {}

    if match_id_datetime is None:
        match_id_datetime = {}

    if mode == "matchweek":

        if api_urls_matchweek is None:
            raise ValueError("api_urls_matchweek is invalid")

        for api_url in api_urls_matchweek:

            data = client.get(api_url)

            for match in data['data']:

                match_id = match['matchId']
                home = slugify(match["homeTeam"]["name"])
                away = slugify(match["awayTeam"]["name"])
                time_kickoff = match['kickoff']

                home_away_dict_match_id[match_id] = {
                    home: away
                }
                match_id_datetime[match_id] = time_kickoff

                match_ids_raw.append(match_id)
        
        return {
            'home_away_dict_match_id': home_away_dict_match_id,
            'match_id_kickoff_time': match_id_datetime,
            'match_ids_raw': match_ids_raw
        }

    elif mode == "stats":
        if api_urls_stats is None:
            raise ValueError("api_urls_stats is invalid")

        api_urls = api_urls_stats

    else:
        if api_urls_momentum is None:
            raise ValueError("api_urls_momentum is invalid")

        api_urls = api_urls_momentum

    if len(match_ids_raw) != len(api_urls):
        raise ValueError(
            "Mismatch between match IDs and API URLs"
        )

    entries = {}

    for match_id, api_url in zip(match_ids_raw, api_urls):
        try:
            data = client.get(api_url)

            entries[match_id] = data

            time.sleep(0.2)

        except requests.exceptions.JSONDecodeError as e:
            print(
                f"Request failed for match {match_id}: {e}"
            )

    return entries
    
def return_home_away_teams(
    home_away_dict_match_id = None
):
    if home_away_dict_match_id is None:
        raise ValueError("home_away_dict_match_id is invalid")
    
    else:
        games = list(home_away_dict_match_id.values())

        home_teams_full = []
        away_teams_full = []

        for game in games:
            for home_team, away_team in game.items():
                home_teams_full.append(home_team)
                away_teams_full.append(away_team)

        return {
            'home_teams_full': home_teams_full,
            'away_teams_full': away_teams_full
        }

def return_home_away_teams_single_game(
    match_info = None
):
    if match_info is None:
        raise ValueError("match_info is invalid")

    return {
        'home': match_info['contestant'][0]['name'],
        'away': match_info['contestant'][1]['name']
    }

def return_match_official(
    live_data = None
):

    if live_data is None:
        raise ValueError("live_data is invalid")
    
    return (
        live_data['matchDetailsExtra']['matchOfficial'][0]['firstName'] + 
        ' ' + 
        live_data['matchDetailsExtra']['matchOfficial'][0]['lastName']
    )

def return_half(
    live_data = None
):
    if live_data is None:
        raise ValueError("live_data is invalid")
    
    match_details = live_data['matchDetails']
    
    return match_details['periodId']

def return_current_goals_home_away(
    live_data = None
):
    if live_data is None:
        raise ValueError("live_data is invalid")

    goals_home = live_data['matchDetails']['scores']['total']['home']
    goals_away = live_data['matchDetails']['scores']['total']['away']

    return goals_home, goals_away

def return_half_time_goals_home_away(
    match_momentum_entry = None
):
    if match_momentum_entry is None:
        raise ValueError("match_momentum_entry is invalid")

    idx, data = match_momentum_entry.items()
    
    live_data = data.get("liveData")

    if live_data is None:
        print(f"Missing liveData for the match ID {idx}")
        return

    hthg = live_data['matchDetails']['scores']['ht']['home']
    htag = live_data['matchDetails']['scores']['ht']['away']

    return hthg, htag

def return_full_time_goals_home_away(
    live_data = None
):
    
    if live_data is None:
        raise ValueError("live_data is invalid")

    fthg = live_data['matchDetails']['scores']['ft']['home']
    ftag = live_data['matchDetails']['scores']['ft']['away']

    return fthg, ftag

def return_momentum_info_live(
    match_momentum_entry = None
):
    if match_momentum_entry is None:
        raise ValueError("match_momentum_entry is invalid")

    _, data = match_momentum_entry.items()

    live_data = data['liveData']

    half = return_half(live_data)

    if half == 1:
        hthg = None
        htag = None

    elif half == 2:
        hthg, htag = return_half_time_goals_home_away(live_data)
        
    elif half == 14:
        hthg, htag = return_half_time_goals_home_away(live_data)
        fthg, ftag = return_full_time_goals_home_away(live_data)

    goals_current_home, goals_current_away = return_current_goals_home_away(data)

    return {
        'goals_current_home': goals_current_home,
        'goals_current_away': goals_current_away,
        'hthg': hthg,
        'htag': htag,
        'fthg': fthg,
        'ftag': ftag
    }

def return_stats_info_live(
    match_stats_entry = None,
):

    if match_stats_entry is None:
        raise ValueError("match_stats_entry is invalid")

    idx, data = match_stats_entry.items()

    if len(data) == 0:
        raise ValueError(f"Statistics for the match with ID {idx} is not yet available")

    if 'cornerTaken' not in data[1]['stats'].keys():
        home_corners = 0
    else:
        home_corners = data[1]['stats']['cornerTaken']

    if 'cornerTaken' not in data[0]['stats'].keys():
        away_corners = 0
    else:
        away_corners = data[0]['stats']['cornerTaken']

    if 'ontargetScoringAtt' not in data[1]['stats'].keys():
        home_shots_on_target = 0
    else:
        home_shots_on_target = data[1]['stats']['ontargetScoringAtt']

    if 'ontargetScoringAtt' not in data[0]['stats'].keys():
        away_shots_on_target = 0
    else:
        away_shots_on_target = data[0]['stats']['ontargetScoringAtt']

    home_team_red_cards = data[1]['stats']['totalRedCard']
    home_team_yellow_cards = data[1]['stats']['totalYelCard']
    home_total_shots = data[1]['stats']['totalScoringAtt']
    home_fouls = data[1]['stats']['fkFoulLost']
    
    away_team_red_cards = data[0]['stats']['totalRedCard']
    away_team_yellow_cards = data[0]['stats']['totalYelCard']
    away_total_shots = data[0]['stats']['totalScoringAtt']
    away_fouls = data[0]['stats']['fkFoulLost']

    return {
        'home_team_red_cards': home_team_red_cards,
        'home_team_yellow_cards': home_team_yellow_cards,
        'home_total_shots': home_total_shots,
        'home_shots_on_target': home_shots_on_target,
        'home_fouls': home_fouls,
        'home_corners': home_corners,  
        'away_team_red_cards': away_team_red_cards,
        'away_team_yellow_cards': away_team_yellow_cards,
        'away_total_shots': away_total_shots,
        'away_shots_on_target': away_shots_on_target,
        'away_fouls': away_fouls,
        'away_corners': away_corners,
    }

def return_momentum_info(
    match_momentum_entries = None
):
    if match_momentum_entries is None:
        raise ValueError("match_momentum_entries is invalid")

    match_officials = []
    home_team_ht_goals = []
    away_team_ht_goals = []
    home_team_ft_goals = []
    away_team_ft_goals = []

    number_of_games = 380

    for idx, data in match_momentum_entries.items():
        match_info = data.get('matchInfo')
        live_data = data.get('liveData')

        if live_data is None:
            if len(data.keys()) == 0:
                continue
                
            print(f"Missing liveData for the match {idx}. Available keys:", data.keys())
            continue

        if match_info is None:
            print(f"matchInfo about match with ID {idx} is not available yet")
            continue
        
        match_officials.append(return_match_official(data))

        if return_half(data) == 2:
            home_team_ht_goals.append(live_data["matchDetails"]["scores"]["ht"]['home'])
            away_team_ht_goals.append(live_data["matchDetails"]["scores"]["ht"]['away'])

        elif return_half(data) == 14:
            home_team_ht_goals.append(live_data["matchDetails"]["scores"]["ht"]['home'])
            away_team_ht_goals.append(live_data["matchDetails"]["scores"]["ht"]['away'])

            home_team_ft_goals.append(live_data['matchDetails']['scores']['ft']['home'])
            away_team_ft_goals.append(live_data['matchDetails']['scores']['ft']['away'])
            
        if return_half(data) == 1:
            print(f"Half-time results for game with ID {idx} are not yet available.")
            continue
            
    number_of_games_that_have_not_happened = number_of_games - len(home_team_ft_goals)

    for _ in range(number_of_games_that_have_not_happened):
        match_officials.append('')
        home_team_ht_goals.append(-1)
        away_team_ht_goals.append(-1)
        home_team_ft_goals.append(-1)
        away_team_ft_goals.append(-1)

    return {
        'match_officials': match_officials,
        'home_team_ht_goals': home_team_ht_goals,
        'away_team_ht_goals': away_team_ht_goals,
        'home_team_ft_goals': home_team_ft_goals,
        'away_team_ft_goals': away_team_ft_goals
    }

def return_stats_info(
    match_stats_entries = None,
):
    if match_stats_entries is None:
        raise ValueError("match_stats_entries is invalid")

    home_team_red_cards = []
    home_team_yellow_cards = []
    home_total_shots = []
    home_shots_on_target = []
    home_fouls = []
    home_corners = []

    away_team_red_cards = []
    away_team_yellow_cards = []
    away_total_shots = []
    away_shots_on_target = []
    away_fouls = []
    away_corners = []

    for _, data in match_stats_entries.items():
        
        if len(data) == 0:
            continue

        side_1 = data[0]['side']
        side_2 = data[1]['side']
        
        if side_1.lower() == "home":
            home_data = data[0]['stats']
            away_data = data[1]['stats']

        elif side_2.lower() == "home":
            home_data = data[1]['stats']
            away_data = data[0]['stats']

        if 'cornerTaken' not in home_data.keys():
            home_corners.append(0)
        else:
            home_corners.append(home_data['cornerTaken'])

        if 'cornerTaken' not in away_data.keys():
            away_corners.append(0)
        else:
            away_corners.append(away_data['cornerTaken'])

        if 'ontargetScoringAtt' not in home_data.keys():
            home_shots_on_target.append(0)
        else:
            home_shots_on_target.append(home_data['ontargetScoringAtt'])

        if 'ontargetScoringAtt' not in away_data.keys():
            away_shots_on_target.append(0)
        else:
            away_shots_on_target.append(away_data['ontargetScoringAtt'])

        home_team_red_cards.append(home_data['totalRedCard'])
        home_team_yellow_cards.append(home_data['totalYelCard'])
        home_total_shots.append(home_data['totalScoringAtt'])
        home_fouls.append(home_data['fkFoulLost'])
        
        away_team_red_cards.append(away_data['totalRedCard'])
        away_team_yellow_cards.append(away_data['totalYelCard'])
        away_total_shots.append(away_data['totalScoringAtt'])
        away_fouls.append(away_data['fkFoulLost'])

    number_of_games_that_have_not_happened = 380 - len(home_team_red_cards)

    for _ in range(number_of_games_that_have_not_happened):
        home_team_red_cards.append(-1)
        home_team_yellow_cards.append(-1)
        home_total_shots.append(-1)
        home_shots_on_target.append(-1)
        home_fouls.append(-1)
        home_corners.append(-1)

        away_team_red_cards.append(-1)
        away_team_yellow_cards.append(-1)
        away_total_shots.append(-1)
        away_shots_on_target.append(-1)
        away_fouls.append(-1)
        away_corners.append(-1)

    return {
        'home_team_red_cards': home_team_red_cards,
        'home_team_yellow_cards': home_team_yellow_cards,
        'home_total_shots': home_total_shots,
        'home_shots_on_target': home_shots_on_target,
        'home_fouls': home_fouls,
        'home_corners': home_corners,  
        'away_team_red_cards': away_team_red_cards,
        'away_team_yellow_cards': away_team_yellow_cards,
        'away_total_shots': away_total_shots,
        'away_shots_on_target': away_shots_on_target,
        'away_fouls': away_fouls,
        'away_corners': away_corners,
    }