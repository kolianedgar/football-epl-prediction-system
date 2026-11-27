from utils import (
    save_json,
    load_all_data,
    convert_datetime_to_local
)

from scripts import (
    return_match_official,
    return_momentum_info_live,
    return_stats_info_live
)

from datetime import datetime

import os
import pandas as pd

path_new_matches = os.getcwd() + "\\data\\primary\\new_matches.csv"

df_upcoming_matches = load_all_data(
    path_new_matches
)

df_upcoming_matches['DateTime_Germany'] = convert_datetime_to_local(
    df=df_upcoming_matches,
    datetime_column_name='DateTime',
    datetime_column_name_new='DateTime_Germany'
)

local_datetimes = df_upcoming_matches['DateTime_Germany']

print('=' * 60)
print(df_upcoming_matches.head())
print('=' * 60)

for datetime_local in local_datetimes:
    print(datetime_local)