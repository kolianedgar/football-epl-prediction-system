from scripts import (
    extract_teams,
    extract_minute,
    return_current_goals_home_away,
    extract_stats_at_the_moment,
    create_momentum_stats_snapshots,
    return_entries_single_match,
    return_half,
    return_match_official
)

import json

from utils import save_json

import os

def update_match_data(
    match_id,
    client = None,
    api_url_momentum = '',
    api_url_stats = '',
    destination_path = None
):
    if client is None:
        raise ValueError('client is invalid')

    if len(api_url_momentum) == 0:
        raise ValueError('api_url_momentum is empty')

    if len(api_url_stats) == 0:
        raise ValueError('api_url_stats is empty')

    if not destination_path:
        project_root = os.path.abspath(os.path.join(os.getcwd(), os.pardir))
        destination_path = os.path.join(
            project_root,
            'data',
            'live_data.json'
        )

    os.makedirs(os.path.dirname(destination_path), exist_ok=True)

    try:
        results_momentum = return_entries_single_match(
            match_id = match_id,
            client = client,
            api_url_momentum = api_url_momentum,
            mode="momentum"
        )

        data = results_momentum[match_id]

        match_info = data['matchInfo']
        live_data = data['liveData']

        home_team, away_team = extract_teams(match_info)
        current_period = return_half(live_data)

        if current_period == 14:
            minute = live_data['matchDetails']['matchLengthMin']

        elif current_period in [1, 2]:
            minute = extract_minute(live_data)
        
        current_goals_home, current_goals_away = return_current_goals_home_away(live_data)

        match_official = return_match_official(live_data)

        results_statistics = return_entries_single_match(
            match_id=match_id,
            client=client,
            api_url_stats=api_url_stats,
            mode='stats'
        )

        data_stats = results_statistics[match_id]

        current_stats = extract_stats_at_the_moment(
            match_stats_entry=data_stats
        )

    finally:
        client.close()

    results_stats_current = create_momentum_stats_snapshots(
        period_id = current_period,
        minute = minute,
        home_goals = current_goals_home,
        away_goals = current_goals_away,
        stats_at_the_moment = current_stats
    )

    print(json.dumps(results_stats_current, indent=4))