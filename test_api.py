import requests

response = requests.get("http://localhost:8000/api/players?limit=1")
data = response.json()
print("API Response (Sample Player):")
print(data['players'][0])
