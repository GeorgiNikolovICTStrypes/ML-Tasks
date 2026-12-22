"""Acceptance checks: these SHOULD fail until the candidate implements endpoints."""
import pytest
from django.contrib.auth import get_user_model
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient
from pastes.models import Paste, AuditEvent, Comment
from unittest.mock import patch
from django.db import DatabaseError


@pytest.mark.django_db
def test_private_paste_is_hidden_from_another_user():
    owner = get_user_model().objects.create_user(username='owner', password='password123!')
    stranger = get_user_model().objects.create_user(username='stranger', password='password123!')
    paste = Paste.objects.create(author=owner, title='Sensitive', content='Do not disclose', visibility='PRIVATE',expires_at = '2027-01-01')
    paste_unlisted = Paste.objects.create(author=owner, title='Paste', content='Unlisted paste', visibility='UNLISTED', expires_at = '2027-01-01')
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION='Token ' + Token.objects.create(user=stranger).key)
    r = client.get(f'/api/v1/pastes/{paste.id}')
    assert r.status_code == 404
    assert 'Do not disclose' not in str(r.content)
    response = client.get(f'/api/v1/pastes/{paste_unlisted.id}')
    assert response.status_code == 200

@pytest.mark.django_db
def test_changes_from_another_user():
    owner = get_user_model().objects.create_user(username='owner', password='password123!')
    stranger = get_user_model().objects.create_user(username='stranger', password='password123!')
    paste = Paste.objects.create(author=owner, title='something', content='Some content', visibility='PUBLIC')
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION='Token ' + Token.objects.create(user=stranger).key)
    response = client.patch(f'/api/v1/pastes/{paste.id}', {"title": "something patched"}, format = "json")
    assert response.status_code == 403
    response = client.delete(f'/api/v1/pastes/{paste.id}')
    assert response.status_code == 403

@pytest.mark.django_db
def test_expired_paste():
    owner = get_user_model().objects.create_user(username='owner', password='password123!')
    stranger = get_user_model().objects.create_user(username='stranger', password='password123!')
    
    paste_public = Paste.objects.create(author=owner, title='something PUBLIC', content='Some content', visibility='PUBLIC', expires_at = "2026-12-16")
    paste_unlisted = Paste.objects.create(author=owner, title='something PUBLIC', content='Some content', visibility='UNLISTED', expires_at = "2026-12-16")
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION='Token ' + Token.objects.create(user=stranger).key)
    response = client.get(f'/api/v1/pastes/{paste_public.id}', format = "json")
    assert response.status_code == 403
    response = client.get(f'/api/v1/pastes/{paste_unlisted.id}', format = "json")
    assert response.status_code == 403

@pytest.mark.django_db
def test_ownership_changes():
    owner = get_user_model().objects.create_user(username='owner', password='password123!')
        
    paste_public = Paste.objects.create(author=owner, title='something PUBLIC', content='Some content', visibility='PUBLIC', expires_at = "2026-12-27")
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION='Token ' + Token.objects.create(user=owner).key)
    
    response = client.patch(f'/api/v1/pastes/{paste_public.id}', {"id":"2032132131"}, format="json")
    assert response.status_code == 400
    
    response = client.patch(f'/api/v1/pastes/{paste_public.id}', {"author":"2032132131"}, format="json")
    assert response.status_code == 400
    
    response = client.patch(f'/api/v1/pastes/{paste_public.id}', {"author_id":"2032132131"}, format="json")
    assert response.status_code == 400
    
    response = client.patch(f'/api/v1/pastes/{paste_public.id}', {"created_at":"2032132131"}, format="json")
    assert response.status_code == 400
    
@pytest.mark.django_db
def test_pagination():
    owner = get_user_model().objects.create_user(username='owner', password='password123!')
        
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION='Token ' + Token.objects.create(user=owner).key)
    
    request = client.get(f'/api/v1/pastes?page=0')
    assert request.status_code == 400
   
    request = client.get(f'/api/v1/pastes?page=wasd')
    assert request.status_code == 400

    request = client.get(f'/api/v1/pastes?page_size=0')
    assert request.status_code == 400
    
    request = client.get(f'/api/v1/pastes?page_size=51')
    assert request.status_code == 400

    request = client.get(f'/api/v1/pastes?page_size=wasd')
    assert request.status_code == 400 

@pytest.mark.django_db
def test_transaction_rollback():
    owner = get_user_model().objects.create_user(username='owner', password='password123!')
    paste = Paste.objects.create(author=owner, title='something PUBLIC', content='Some content', visibility='PUBLIC', expires_at = "2026-12-27")

    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION='Token ' + Token.objects.create(user=owner).key)

    with patch.object(Paste, 'delete',side_effect =DatabaseError("BOOM")):
        with pytest.raises(DatabaseError):
            client.delete(f'/api/v1/pastes/{paste.id}')

    assert Paste.objects.filter(id = paste.id).exists()
    assert not AuditEvent.objects.filter(paste_uuid = paste.id).exists()
    
    client.delete(f'/api/v1/pastes/{paste.id}')
    
    assert not Paste.objects.filter(id = paste.id).exists()
    assert  AuditEvent.objects.filter(paste_uuid = paste.id).exists()

@pytest.mark.django_db
def test_daily_gaps():
    owner = get_user_model().objects.create_user(username='owner', password='password123!')

    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION='Token ' + Token.objects.create(user=owner).key)
    client.post('/api/v1/pastes', {'title': 'title1', 'content':"content1", "visibility": 'PUBLIC',"expires_at" : "2026-12-27"}, format="json")
    client.post('/api/v1/pastes', {'title': 'title2', 'content':"content2", "visibility": 'UNLISTED',"expires_at" : "2026-12-27"}, format="json")
    client.post('/api/v1/pastes', {'title': 'title3', 'content':"content3", "visibility": 'PRIVATE',"expires_at" : "2026-12-27"}, format="json")
    id = Paste.objects.latest('created_at').id
    client.post(f'/api/v1/pastes/{id}/comments', {"body":"comment1"}, format="json")
    response = client.get('/api/v1/analytics/daily?from=2026-12-20&to=2026-12-23')
    assert response.json() == {'from': '2026-12-20',
                                'to': '2026-12-23',
                                'timezone': 'UTC',
                                'days': [{'date': '2026-12-20', 'posts_created': 0, 'comments_created': 0},
                                             {'date': '2026-12-21', 'posts_created': 0, 'comments_created': 0},
                                             {'date': '2026-12-22', 'posts_created': 3, 'comments_created': 1},
                                             {'date': '2026-12-23', 'posts_created': 0, 'comments_created': 0}]}

@pytest.mark.django_db
def test_comment_on_private():
    owner = get_user_model().objects.create_user(username='owner', password='password123!')
    stranger = get_user_model().objects.create_user(username = 'stranger', password= 'password123!')
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION='Token ' + Token.objects.create(user=stranger).key)
    paste_private = Paste.objects.create(author=owner, title='something PUBLIC', content='Some content', visibility='PRIVATE', expires_at = "2026-12-26")
    paste_expired = Paste.objects.create(author=owner, title='something PUBLIC', content='Some content', visibility='PUBLIC', expires_at = "2026-12-16")
    response = client.post(f'/api/v1/pastes/{paste_expired.id}/comments', {"body":"weweaewa"}, format='json')
    assert response.status_code == 404
    response = client.post(f'/api/v1/pastes/{paste_private.id}/comments', {"body":"weweaewa"}, format='json')
    assert response.status_code == 403

    
