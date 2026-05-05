"""Test natural language endpoints"""

import requests
import json
import time

# Wait a moment for server to fully start
time.sleep(2)

print('=' * 80)
print('DEMO: Natural Language Response Formatting')
print('=' * 80)

# Test 1: Demo endpoint
print('\n1. DEMO ENDPOINT (Natural Language Examples):')
print('-' * 80)
resp = requests.get('http://localhost:8001/api/chat/demo-natural-language')
if resp.status_code == 200:
    data = resp.json()
    for i, demo in enumerate(data['demos'], 1):
        print(f"\nExample {i}:")
        print(f"Query: {demo['query']}")
        print(f"Response:\n{demo['formatted_response']}")
else:
    print(f'Error: {resp.status_code}')

# Test 2: Format results endpoint with sample data
print('\n\n2. FORMAT RESULTS ENDPOINT:')
print('-' * 80)
resp = requests.post('http://localhost:8001/api/chat/format-results', json={
    'query': 'Show me top 3 products by revenue',
    'results': [
        {'product': 'Widget A', 'revenue': 150000},
        {'product': 'Widget B', 'revenue': 125000},
        {'product': 'Widget C', 'revenue': 98500}
    ],
    'total_count': 3
})
if resp.status_code == 200:
    data = resp.json()
    print(f"Query: {data['original_query']}")
    print(f"\nNatural Language Output:")
    print(data['natural_language'])
    print(f"\nExtracted Insights:")
    for insight in data['insights']:
        print(f'  • {insight}')
else:
    print(f'Error: {resp.status_code}')
    print(resp.text)

print('\n' + '=' * 80)
print('Demo complete!')
