import pytest
from rest_framework.test import APIClient

@pytest.mark.django_db
def test_locations_follow_original_response_contract():
    c=APIClient()
    created=c.post('/locations',{'country':'Bulgaria','city':'Plovdiv','street':'Main','number':'10','imageUrl':'https://example.test/map.png'},format='json')
    assert created.status_code==200
    assert created.data['city']=='Plovdiv'
    assert isinstance(c.get('/locations').data,list)
    assert c.delete('/locations/'+str(created.data['id'])).data is True
