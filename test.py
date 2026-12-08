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

import os
from datetime import datetime
from zoneinfo import ZoneInfo
import json

path_new_matches = os.getcwd() + '\\data\\primary\\new_matches.csv'

api_url_momentum = "https://sdp-prem-prod.premier-league-prod.pulselive.com/api/v1/matches/2645312/momentum"
api_url_stats = "https://sdp-prem-prod.premier-league-prod.pulselive.com/api/v3/matches/2645312/stats"
client = APIClient()

new_matches = load_all_data(path_new_matches)

upcoming_match_ids = return_upcoming_match_ids(
    df = new_matches,
    local_datetime_column_name='DateTime_local',
    match_id_column_name='matchID'
)

metadata_dist = {}
upcoming_matches = new_matches.loc[new_matches['matchID'].isin(upcoming_match_ids)]

momentum_urls_upcoming_matches = []
stats_urls_upcoming_matches = []

if len(upcoming_match_ids) == 0:
    print('There are no upcoming matches')

for idx in upcoming_match_ids:
    momentum_urls_upcoming_matches.append(change_match_id(url=api_url_momentum, match_id=idx))
    stats_urls_upcoming_matches.append(change_match_id(url=api_url_stats, match_id=idx))

for match_id, momentum_url in zip(upcoming_match_ids, momentum_urls_upcoming_matches):
    metadata_dist[match_id] = create_metadata(
        match_id=match_id,
        client=client,
        api_url_momentum=momentum_url
    )

momentum_entries_upcoming_matches = {}
stats_entries_upcoming_matches = {}

for idx, momentum_url, stats_url in zip(upcoming_match_ids, momentum_urls_upcoming_matches, stats_urls_upcoming_matches):
    momentum_entries_upcoming_matches[idx] = return_entries_single_match(
        match_id=idx,
        client=client,
        api_url_momentum=momentum_url,
        mode='momentum'
    )

    stats_entries_upcoming_matches[idx] = return_entries_single_match(
        match_id=idx,
        client=client,
        api_url_stats=stats_url,
        mode='stats'
    )

for idx, data in momentum_entries_upcoming_matches.items():
    if check_if_game_is_ongoing(data):
        print(f'Match with ID {idx} is ongoing')
    else:
        print(f'Match with ID {idx} has not started yet')

# update_match_data(
#     match_id=2645313,
#     client=client,
#     api_url_momentum=api_url_momentum,
#     api_url_stats=api_url_stats
# )