from scripts import (
    update_match_data,
    create_metadata, 
    return_upcoming_match_ids,
    return_entries_single_match
)

from utils.client_api import APIClient
from utils import (
    load_all_data,
    change_match_id,
    check_if_game_is_ongoing
)

import time

import os

path_new_matches = os.getcwd() + '\\data\\primary\\new_matches.csv'
POLL_INTERVAL_SECONDS = 60

api_url_momentum = "https://sdp-prem-prod.premier-league-prod.pulselive.com/api/v1/matches/2645312/momentum"
api_url_stats = "https://sdp-prem-prod.premier-league-prod.pulselive.com/api/v3/matches/2645312/stats"
client = APIClient()

new_matches = load_all_data(path_new_matches)

upcoming_match_ids = return_upcoming_match_ids(
    df = new_matches,
    local_datetime_column_name='DateTime_local',
    match_id_column_name='matchID'
)

upcoming_matches = {}
metadata_dist = {}

momentum_urls_upcoming_matches = []
stats_urls_upcoming_matches = []

momentum_entries_upcoming_matches = {}
stats_entries_upcoming_matches = {}

for idx in upcoming_match_ids:
    momentum_urls_upcoming_matches.append(change_match_id(url=api_url_momentum, match_id=idx))
    stats_urls_upcoming_matches.append(change_match_id(url=api_url_stats, match_id=idx))

for idx, url_momentum, url_stats in zip(
    upcoming_match_ids,
    momentum_urls_upcoming_matches,
    stats_urls_upcoming_matches
):

    create_metadata(
        match_id=idx,
        client=client,
        api_url_momentum=url_momentum
    )

    momentum_entries_upcoming_matches[idx] = return_entries_single_match(
        match_id = idx,
        client = client,
        api_url_momentum = url_momentum,
        mode = 'momentum'
    )

    stats_entries_upcoming_matches[idx] = return_entries_single_match(
        match_id = idx,
        client = client,
        api_url_stats = url_stats,
        mode = 'stats'
    )
    
    upcoming_matches[idx] = {
        'url_momentum': url_momentum,
        'url_stats': url_stats,
        'initial_momentum_entry': momentum_entries_upcoming_matches[idx],
        'initial_stats_entry': stats_entries_upcoming_matches[idx],
        'has_started': False
    }

try:
    while upcoming_matches:
        finished_matches = []

        for idx, match in upcoming_matches.items():
            results_momentum = return_entries_single_match(
                match_id=idx,
                client=client,
                api_url_momentum=upcoming_matches['url_momentum'],
                mode='momentum'
            )

            live_entry = results_momentum[idx]

            if check_if_game_is_ongoing(live_entry):
                match['has_started'] = True

                print(f"Match with ID {idx} is ongoing. Updating data...")

                update_match_data(
                    match_id=idx,
                    client=client,
                    api_url_momentum=match['url_momentum'],
                    api_url_stats=match['url_stats']
                )

            elif match['has_started']:
                print(f'Match with ID {idx} has finished. Stopping updates for this match.')

                finished_matches.append(idx)

            else:
                print(f"Match with ID {idx} has not started yet. Waiting...")

        for idx in finished_matches:
            del upcoming_matches[idx]

        if upcoming_matches:
            time.sleep(POLL_INTERVAL_SECONDS)

finally:
    client.close()
    print("All matches finished. Client closed.")