
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    r = client.get('/healthz')
    assert r.status_code == 200

def test_signup_login_create_video_feed():
    # signup
    r = client.post('/auth/signup', json={'email':'a@b.com','password':'x'})
    assert r.status_code == 200
    user_id = r.json()['id']

    # login
    r = client.post('/auth/login', json={'email':'a@b.com','password':'x'})
    assert r.status_code == 200

    # create video
    v = {'title':'Cats playing piano','description':'funny cats make music','tags':['cats','music','piano']}
    r = client.post(f'/videos?user_id={user_id}', json=v)
    assert r.status_code == 200
    vid = r.json()['id']

    # like interaction to seed profile
    r = client.post('/interactions', json={'user_id':user_id,'video_id':vid,'kind':'like'})
    assert r.status_code == 200

    # feed
    r = client.get(f'/feed/personalized?user_id={user_id}')
    assert r.status_code == 200
    assert isinstance(r.json(), list)
