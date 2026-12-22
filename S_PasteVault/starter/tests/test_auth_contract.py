import pytest
from rest_framework.test import APIClient

@pytest.mark.django_db
def test_register_login_and_reject_bad_password():
    client = APIClient()
    response = client.post('/api/v1/auth/register',
        {'username': 'testalice', 'email': 'alice@example.test', 'password': 'TestPassword123!'}, format='json')
    assert response.status_code == 201
    assert 'password' not in response.data
    response = client.post('/api/v1/auth/login',
        {'username': 'testalice', 'password': 'TestPassword123!'}, format='json')
    assert response.status_code == 200 and response.data['token']
    bad = client.post('/api/v1/auth/login',
        {'username': 'testalice', 'password': 'wrongpass'}, format='json')
    assert bad.status_code == 401


