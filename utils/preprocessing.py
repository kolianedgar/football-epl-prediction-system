import pandas as pd
import re

def remove_invalid_rows(
    df,
    column_of_reference
):
    if column_of_reference not in df.columns:
        raise ValueError(f"Column {column_of_reference} not found")

    return df[df[column_of_reference].notna()]

def keep_features_until_certain_one(
    df,
    column_name
):
    if column_name not in df.columns:
        raise ValueError(f"Column {column_name} not found")

    return df.iloc[:, :df.columns.tolist().index(column_name)]

def remove_columns(
    df,
    columns
):
    columns_to_drop = []

    for column_ref in columns:
        if column_ref not in df.columns:
            raise ValueError(f"Column {column_ref} not found")

        columns_to_drop.append(column_ref)
        
    return df.drop(columns = columns_to_drop)

def parse_date(
    df,
    date_column_name,
    format,
    day_first = False
):
    if date_column_name not in df.columns:
        raise ValueError(f"Column {date_column_name} not found")
    
    df[date_column_name] = pd.to_datetime(df[date_column_name].astype(str), format=format, dayfirst=day_first)
    return df[date_column_name]

def parse_time(
    df,
    time_column_name
):
    if time_column_name not in df.columns:
        raise ValueError(f"Column {time_column_name} not found")

    df[time_column_name] = pd.to_datetime(df[time_column_name].astype(str), format='%H:%M:%S').dt.tz_localize("GMT")
    df[time_column_name] = df[time_column_name].dt.time
    
    return df[time_column_name]

def create_datetime(
    df,
    date_column_name,
    time_column_name,
    datetime_column_name
):
    if date_column_name not in df.columns:
        raise ValueError(f"Column {date_column_name} not found")
    
    if time_column_name not in df.columns:
        raise ValueError(f"Column {time_column_name} not found")

    df[datetime_column_name] = pd.to_datetime(df[date_column_name].astype(str) + ' ' + df[time_column_name].astype(str))
    
    df[date_column_name] = pd.to_datetime(df[date_column_name])

    return df[datetime_column_name]

def check_missing_values(
    df,
    column
):
    if column not in df.columns:
        raise ValueError(f"Column {column} not found")

    return df[column].isna().sum()

def sort_chronologically(
    df,
    date_column = '',
    mode = "date",
    datetime_column = ''
):

    if mode.lower() not in ['date', 'datetime']:
        raise ValueError(f"Mode {mode} is invalid")

    if mode.lower() == 'date':
        if date_column not in df.columns:
            raise ValueError(f"Column {date_column} not found")

        if date_column is not None:
<<<<<<< HEAD
            df = df.sort_values(by=date_column, ascending=True).reset_index(drop=True)
=======
            df = df.sort_values(by=date_column, inplace=True).reset_index(drop=True)
>>>>>>> 6aede7ba4fd6b0224732cdf9fe0258b0cba7ece0
            return df
        
        elif len(date_column) == 0:
            raise ValueError("Name of date_column is empty")

    if mode.lower() == 'datetime':
        if datetime_column not in df.columns:
            raise ValueError(f"Column {datetime_column} not found")

        if len(datetime_column) != 0:
            df = df.sort_values(by=datetime_column, ascending = True).reset_index(drop=True)
            return df

        else:
            raise ValueError("datetime_column is invalid")

def format_team_names(
    df,
    team_column_name = ''
):
    if not team_column_name:
        raise ValueError("Please provide a valid column name")

    if team_column_name not in df.columns.tolist():
        raise ValueError(f"{team_column_name} not found in the DataFrame")

    mapping = {
        "Brighton And Hove Albion": "Brighton",
        "Manchester City": "Man City",
        "Manchester United": "Man United",
        "Leeds United": "Leeds",
        "Tottenham Hotspur": "Tottenham",
        "Hull City": "Hull",
        "Newcastle United": "Newcastle",
        "Coventry City": "Coventry",
        "Ipswich Town": "Ipswich",
        "Nottingham Forest": "Nott'm Forest"
    }

    df[team_column_name] = df[team_column_name].replace(mapping, regex=True)
    
    return df[team_column_name]

def convert_datetime_to_local(
    df: pd.DataFrame,
    datetime_column_name: str = '',
    datetime_column_name_new: str = ''
) -> pd.Series:
    
    if not datetime_column_name:
        raise ValueError("Please provide a valid name for the DateTime column")
    if datetime_column_name not in df.columns:
        raise ValueError(f"{datetime_column_name} not found in the DataFrame")

    if not datetime_column_name_new:
        datetime_column_name_new = "DateTime_Local"

    # Compute on a temporary Series instead of mutating df
    utc_series = pd.to_datetime(df[datetime_column_name])
    local_series = utc_series.dt.tz_localize('GMT').dt.tz_convert('Europe/Berlin')

    return local_series.rename(datetime_column_name_new)

def standardise_referee_name(
    df,
    referee_column_name=''
):
    if len(referee_column_name) == 0:
        raise ValueError('name of the referee column is empty')
    
    if referee_column_name not in df.columns:
        raise ValueError(f'{referee_column_name} not found in the columns of DataFrame')

    df[referee_column_name] = df[referee_column_name].str.split()

    first_initials = df[referee_column_name].str[0].str[0]
    last_names = df[referee_column_name].str[-1]

    df[referee_column_name] = first_initials + ' ' + last_names

    return df[referee_column_name]
