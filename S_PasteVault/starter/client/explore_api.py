"""Small real HTTP client. Requires requests and a running Django server."""
import argparse
import requests

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--base', default='http://127.0.0.1:8000')
    parser.add_argument('--user', default='alice')
    parser.add_argument('--password', default='ExamDemoPassword123!')
    args = parser.parse_args()
    session = requests.Session()
    r = session.post(args.base + '/api/v1/auth/login', json={'username': args.user, 'password': args.password}, timeout=5)
    r.raise_for_status()
    session.headers.update({'Authorization': 'Token ' + r.json()['token']})
    for endpoint in ('/health', '/api/v1/pastes?page=1&page_size=10'):
        result = session.get(args.base + endpoint, timeout=5)
        print(endpoint, result.status_code, result.text[:400])

if __name__ == '__main__': main()
