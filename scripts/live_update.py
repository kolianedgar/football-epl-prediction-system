from scripts import (
    extract_teams,
    extract_minute,
    return_current_goals_home_away,
    extract_stats_at_the_moment,
    create_momentum_stats_snapshots,
    return_entries_single_match,
    return_half,
    return_match_official,
    # return_home_away_teams_single_game,
    return_local_date_and_time
)

import json

import os

def create_metadata(
    match_id,
    client = None,
    api_url_momentum = '',
    destination_path = None
):
    if not client:
        raise ValueError('client is invalid')

    if not api_url_momentum:
        raise ValueError('api_url_momentum is invalid')

    if not destination_path:
        project_root = os.path.abspath(os.getcwd())
        destination_path = os.path.join(
            project_root,
            'data\\live\\',
            f'live_data_{match_id}.json'
        )

    try:
        results_momentum = return_entries_single_match(
            match_id=match_id,
            client = client,
            api_url_momentum=api_url_momentum,
            mode='momentum'
        )
        
        data = results_momentum[match_id]

        live_data = data.get('liveData')

        if not live_data:
            raise KeyError(f'liveData for the given match ID {match_id} not found')

        match_info = data.get('matchInfo')

        if not match_info:
            raise KeyError(f'matchInfo for the given match ID {match_id} not found')
        
        referee = return_match_official(live_data=live_data)
        home_team, away_team = extract_teams(match_info)

        kickoff_local_datetime = return_local_date_and_time(match_id, match_info=match_info)

        metadata = {
            'matchID': match_id,
            'match_official': referee,
            'homeTeam': home_team,
            'awayTeam': away_team,
            'localDateTime': str(kickoff_local_datetime)
        }

        try:
            with open(destination_path, mode='r', encoding='utf-8') as fp:
                data = json.load(fp)
        except FileNotFoundError:
            data = {}

        data['metadata'] = metadata

        with open(destination_path, mode='w', encoding='utf-8') as fp:
            json.dump(data, fp, indent=4)

    finally:
        client.close()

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
        project_root = os.path.abspath(os.getcwd())
        destination_path = os.path.join(
            project_root,
            'data\\live\\',
            f'live_data_{match_id}.json'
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

        results_stats_current = create_momentum_stats_snapshots(
            minute=minute,
            period_id = current_period,
            home_goals = current_goals_home,
            away_goals = current_goals_away,
            stats_at_the_moment = current_stats
        )

        try:
            with open(destination_path, mode='r', encoding='utf-8') as fp:
                data = json.load(fp)
        except FileNotFoundError:
            data = {}

        data['data'] = results_stats_current

        with open(destination_path, mode='w', encoding='utf-8') as fp:
            json.dump(data, fp, indent=4)

    finally:
        client.close()
