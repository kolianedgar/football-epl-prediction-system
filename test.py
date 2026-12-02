from scripts import update_match_data
from utils.client_api import APIClient

api_url_momentum = "https://sdp-prem-prod.premier-league-prod.pulselive.com/api/v1/matches/2645312/momentum"
api_url_stats = "https://sdp-prem-prod.premier-league-prod.pulselive.com/api/v3/matches/2645312/stats"
client = APIClient()

update_match_data(
    match_id=2645313,
    client=client,
    api_url_momentum=api_url_momentum,
    api_url_stats=api_url_stats
)