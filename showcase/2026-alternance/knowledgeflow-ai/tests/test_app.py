import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend import app as a
from fastapi.testclient import TestClient
import pytest
@pytest.fixture
def client(tmp_path,monkeypatch):
 monkeypatch.setattr(a,'DB',str(tmp_path/'test.db'));monkeypatch.setattr(a,'SECRET','x'*40);monkeypatch.setattr(a,'MODE','lexical');return TestClient(a.app)
def account(c,name='alice'):
 data={'name':name,'password':'a-good-password'};assert c.post('/register',json=data).status_code==201
 return {'Authorization':'Bearer '+c.post('/login',json=data).json()['access_token']}
def test_auth(client):
 assert client.get('/documents').status_code==401
 h=account(client);assert client.get('/documents',headers=h).json()==[]
 assert client.post('/login',json={'name':'alice','password':'wrong-password'}).status_code==401
def test_isolation_and_search(client):
 h=account(client);other=account(client,'bob')
 assert client.post('/documents',headers=h,json={'title':'Runbook','text':'Kubernetes déploiement validation rollback'}).status_code==201
 assert client.post('/search',headers=h,json={'question':'Kubernetes'}).json()['sources'][0]['title']=='Runbook'
 assert client.post('/search',headers=other,json={'question':'Kubernetes'}).json()['sources']==[]
 assert client.delete('/documents/Runbook',headers=other).json()['deleted']==0
 assert client.delete('/documents/Runbook',headers=h).json()['deleted']==1
def test_rag(client,monkeypatch):
 h=account(client);client.post('/documents',headers=h,json={'title':'Guide','text':'Le délai est trois jours'})
 monkeypatch.setattr(a,'ollama',lambda path,data:{'message':{'content':'Trois jours [1]'}})
 r=client.post('/ask',headers=h,json={'question':'délai'}).json();assert r['answer']=='Trois jours [1]' and r['sources']
 assert client.post('/ask',headers=h,json={'question':'astronomie'}).json()['sources']==[]
def test_meeting(client,monkeypatch):
 h=account(client);monkeypatch.setattr(a,'ollama',lambda *args:{'message':{'content':'Action : préparer la recette'}})
 assert 'recette' in client.post('/meeting',headers=h,json={'text':'Préparer la recette'}).json()['summary']
def test_semantic(client,monkeypatch):
 monkeypatch.setattr(a,'MODE','semantic');monkeypatch.setattr(a,'embed',lambda s:[1.,0.])
 h=account(client);client.post('/documents',headers=h,json={'title':'Guide','text':'Validation de livraison'})
 assert client.post('/search',headers=h,json={'question':'recette'}).json()['sources'][0]['score']==1
