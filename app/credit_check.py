# pip install runwayml
from runwayml import RunwayML
from app.config import RUNWAYML_API_KEY

# The env var RUNWAYML_API_SECRET is expected to contain your API key.
client = RunwayML(api_key=RUNWAYML_API_KEY)

details = client.organization.retrieve()
print(details)
print(details.creditBalance)