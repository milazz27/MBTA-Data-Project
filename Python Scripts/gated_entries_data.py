import os
import requests
from dotenv import load_dotenv
import pandas as pd

base = "https://services1.arcgis.com/ceiitspzDAHrdGO1/arcgis/rest/services/GSE/FeatureServer/0/query?where=1%3D1&outFields=*&outSR=4326&f=json"

response = requests.get(base)
response.raise_for_status()
data = response.json()

keys = data.keys()
features = data["features"]

df = pd.DataFrame(
    [feature["attributes"] for feature in features]
)

print(df.head())
