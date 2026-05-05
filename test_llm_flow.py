"""Test LLM-powered conversational query flow"""

import requests
import json
import time

# Wait for server
time.sleep(2)

print('=' * 100)
print('DEMO: Complete LLM-Powered Conversational Query Flow')
print('=' * 100)

# Test queries
test_queries = [
    "Show me the top customers",
    "List all recent orders",
    "Get top selling products",
]

for query in test_queries:
    print(f"\n{'=' * 100}")
    print(f"USER: {query}")
    print('-' * 100)
    
    response = requests.post(
        'http://localhost:8001/api/chat/query',
        json={
            'query': query,
            'user_id': 'test_user',
            'session_id': 'test_session',
            'history': []
        }
    )
    
    if response.status_code == 200:
        data = response.json()
        
        print(f"\nRESPONSE TYPE: {data.get('type')}")
        print(f"\nGENERATED SQL:")
        print(data.get('sql'))
        print(f"\nTABLES USED: {', '.join(data.get('tables_used', []))}")
        print(f"CONFIDENCE: {data.get('confidence', 0):.1%}")
        
        print(f"\n{'CHATBOT RESPONSE (Natural Language):':}")
        print('-' * 100)
        natural_lang = data.get('natural_language', 'N/A')
        print(natural_lang)
        
        print(f"\n{'EXPLANATION:':}")
        print(data.get('explanation', 'N/A'))
    else:
        print(f"Error: {response.status_code}")
        print(response.json())

print('\n' + '=' * 100)
print('Demo complete!')
print('=' * 100)
