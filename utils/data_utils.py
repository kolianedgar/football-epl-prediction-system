import re
import numpy as np
import pandas as pd

def _change_matchweek(url, matchweek):
    pattern = r"(matchweek=)\d+"
    return re.sub(pattern, rf"\g<1>{matchweek}", url)

def change_match_id(url, match_id):
    pattern = r"(/matches/)\d+"
    return re.sub(pattern, rf"\g<1>{match_id}", url)

def slugify(name):
    return re.sub(r"-+", "-", re.sub(
        r"[^a-z0-9]+", "-", name.lower()
    )).strip("-")

def determine_result_of_ht(row):
    if row['HTHG'] == row['HTAG'] == -1:
        return None
    elif row['HTHG'] > row['HTAG']:
        return 'H'
    elif row['HTHG'] < row['HTAG']:
        return 'A'
    elif row['HTHG'] == np.nan and row['HTAG'] == np.nan:
        return None
    elif row['HTHG'] == row['HTAG']:
        return 'D'

def determine_result_of_ft(row):
    if row['HTHG'] == row['HTAG'] == -1:
        return None
    elif row['FTHG'] > row['FTAG']:
        return 'H'
    elif row['FTHG'] < row['FTAG']:
        return 'A'
    elif row['FTHG'] is None and row['FTAG'] is None:
        return None
    elif row['FTHG'] == row['FTAG']:
        return 'D'

def check_if_game_is_ongoing(
    match_momentum = None
):
    if not match_momentum:
        raise ValueError("match_momentum is None")

    live_data = match_momentum.get('liveData')

    if not live_data:
        raise KeyError('liveData not found in match_momentum')

    match_details = live_data.get('matchDetails')

    if not match_details:
        raise KeyError('matchDetails not found in liveData')

    match_status = match_details.get('matchStatus')

    if not match_status:
        raise KeyError('matchStatus not found in matchDetails')
    
    elif match_status == 'Playing':
        return True
    
    elif match_status == 'Played':
        return False
    
def create_api_urls(
    url_base = None,
    number_of_matchweeks = 38,
    match_ids = None,
    mode = "matchweek"
):

    api_urls_matchweek = []
    api_urls_momentum = []
    api_urls_stats = []

    if url_base is None:
        raise ValueError("URL of the API is None")

    if mode not in ['matchweek', 'momentum', 'stats']:
        raise ValueError(f"Mode {mode} is invalid")

    if mode == "matchweek":
        for i in range(1, number_of_matchweeks+1):
            api_urls_matchweek.append(_change_matchweek(url_base, i))
            
        return api_urls_matchweek
    
    elif mode == "momentum" and match_ids is None:
        raise ValueError(f"match_ids is None. Mode: {mode}")

    elif mode == "momentum" and match_ids is not None:
        for idx in match_ids:
            api_urls_momentum.append(change_match_id(url_base, idx))

        return api_urls_momentum

    elif mode == "stats" and match_ids is None:
        raise ValueError(f"match_ids is None. Mode: {mode}")

    elif mode == "stats" and match_ids is not None:
        for idx in match_ids:
            api_urls_stats.append(change_match_id(url_base, idx))

        return api_urls_stats