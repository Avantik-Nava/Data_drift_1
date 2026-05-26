import json
import urllib.request

req = urllib.request.Request(
    'http://127.0.0.1:5000/api/run-drift',
    data=b'{}',
    headers={'Content-Type': 'application/json'},
    method='POST'
)
with urllib.request.urlopen(req, timeout=30) as response:
    data = json.load(response)

print(data['status'])
print(data.get('drift_score'))
print(data.get('statistics', {}).get('drifted_count'))
print(data.get('visualization', {}).get('projection_type'))
