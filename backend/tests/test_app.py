import os,tempfile
from pathlib import Path
os.environ['DATABASE_URL']='sqlite:///'+str(Path(tempfile.mkdtemp())/'test.db')
os.environ['CORS_ORIGINS']='https://businessiq.example/'
from fastapi.testclient import TestClient
from app import app
from io import BytesIO
import pandas as pd
client=TestClient(app)

def test_render_probes_and_api_cache_headers():
    assert client.get('/').json()['service']=='BusinessIQ API'
    assert client.head('/').status_code==200
    assert client.head('/').content==b''
    assert client.head('/api/health').status_code==200
    response=client.get('/api/health')
    assert response.json()=={'status':'ok'}
    assert response.headers['cache-control']=='no-store'
    assert client.get('/api/dashboard').headers['cache-control']=='no-store'

def test_explicit_cors_origins_and_preflight():
    headers={'Origin':'https://businessiq.example','Access-Control-Request-Method':'POST','Access-Control-Request-Headers':'authorization,content-type'}
    response=client.options('/api/auth/demo',headers=headers)
    assert response.status_code==200
    assert response.headers['access-control-allow-origin']=='https://businessiq.example'
    headers['Origin']='https://untrusted.example'
    response=client.options('/api/auth/demo',headers=headers)
    assert response.status_code==400
    assert 'access-control-allow-origin' not in response.headers

def test_health_reports_database_failure_without_exposing_credentials(monkeypatch):
    from app import engine
    from sqlalchemy.exc import SQLAlchemyError
    def unavailable(): raise SQLAlchemyError('secret connection details')
    monkeypatch.setattr(engine,'connect',unavailable)
    response=client.get('/api/health')
    assert response.status_code==503
    assert response.json()=={'detail':'Database temporarily unavailable'}
def headers(token): return {'Authorization':'Bearer '+token}
def reg(name):
    r=client.post('/api/auth/register',json={'name':name,'email':name+'@example.test','password':'test-password-123','organization':name+' Retail'}); assert r.status_code==200,r.text; return headers(r.json()['token'])
def test_demo_full_workflow():
    r=client.post('/api/auth/demo'); assert r.status_code==200,r.text; h=headers(r.json()['token'])
    d=client.get('/api/dashboard',headers=h).json(); assert d['count']>2500 and d['kpis']['revenue']>0
    assert abs(d['kpis']['revenue']-d['kpis']['cost']-d['kpis']['profit'])<.001
    b=client.get('/api/dashboard?branch=Hyderabad',headers=h).json(); assert 0<b['count']<d['count']
    f=client.get('/api/forecast?horizon=7',headers=h); assert f.status_code==200,f.text; f=f.json(); assert len(f['forecast'])==7 and len(f['comparison'])==2 and f['metrics']['mae']>=0
    assert client.get('/api/models',headers=h).json()
    for p in ['insights','customers','inventory','audit','transactions']:
        assert client.get('/api/'+p,headers=h).status_code==200
    r=client.post('/api/chat',headers=h,json={'message':'Compare branches'}); assert 'Hyderabad' in r.json()['answer']
    s=client.post('/api/simulate',headers=h,json={'price_change':10,'volume_change':0,'cost_change':0}).json(); assert abs(s['scenario']['revenue']-s['base']['revenue']*1.1)<.01
    for kind,magic in [('pdf',b'%PDF'),('xlsx',b'PK'),('csv',b'\xef\xbb\xbf')]:
        r=client.get('/api/reports/'+kind,headers=h); assert r.status_code==200 and r.content.startswith(magic)
    assert client.post('/api/auth/logout',headers=h).status_code==200
    assert client.get('/api/dashboard',headers=h).status_code==401

def test_csv_mapping_and_isolation():
    a,b=reg('Alice'),reg('Bob'); assert client.get('/api/dashboard',headers=a).json()['count']==0
    raw=b'date,order_id,product,quantity,unit_price,unit_cost\n2026-01-01,A1,Widget,2,100,60\n2026-01-01,A1,Widget,2,100,60\n'
    r=client.post('/api/imports/upload',headers=a,files={'file':('sales.csv',raw,'text/csv')}); assert r.status_code==200,r.text; d=r.json(); path='/api/imports/'+d['id']; body={'mapping':d['mapping']}
    assert client.post(path+'/validate',headers=b,json=body).status_code==404
    v=client.post(path+'/validate',headers=a,json=body).json(); assert v['valid']==1 and v['duplicates']==1 and v['invalid']==0
    assert client.post(path+'/commit',headers=a,json=body).json()['imported']==1
    assert client.post(path+'/commit',headers=a,json=body).status_code==409
    assert client.get('/api/dashboard',headers=a).json()['kpis']['profit']==80
    assert client.get('/api/dashboard',headers=b).json()['count']==0
    assert client.get('/api/forecast',headers=a).status_code==400
    assert client.post('/api/auth/login',json={'email':'alice@example.test','password':'wrong'}).status_code==401
    assert client.post('/api/auth/login',json={'email':'alice@example.test','password':'test-password-123'}).status_code==200

def test_excel_invalid_and_manual_stock():
    h=reg('Charlie'); out=BytesIO(); pd.DataFrame([{'Date':'2026-02-01','Order ID':'X1','Product':'Thing','Qty':-2,'Price':100}]).to_excel(out,index=False)
    d=client.post('/api/imports/upload',headers=h,files={'file':('invalid.xlsx',out.getvalue())}).json(); p='/api/imports/'+d['id']; b={'mapping':d['mapping']}; v=client.post(p+'/validate',headers=h,json=b); assert v.status_code==200 and v.json()['invalid']==1; assert client.post(p+'/commit',headers=h,json=b).status_code==400
    r=client.post('/api/transactions',headers=h,json={'date':'2026-02-01','order_id':'M1','product':'Thing','quantity':2,'unit_price':120,'unit_cost':40}); assert r.status_code==200,r.text
    assert client.post('/api/inventory',headers=h,json={'product':'Thing','branch':'Main','quantity':0,'lead_days':30}).status_code==200
    assert client.get('/api/inventory',headers=h).json()[0]['suggested']==2
    assert client.get('/api/dashboard',headers=h).json()['kpis']['profit']==160

def test_team_viewer_permissions_and_switch():
    a,b=reg('Delta'),reg('Echo'); oid=client.get('/api/auth/me',headers=a).json()['org_id']
    assert client.post('/api/workspaces/switch',headers=b,json={'org_id':oid}).status_code==404
    code=client.post('/api/team/invite',headers=a,json={'role':'viewer'}).json()['code']; joined=client.post('/api/workspaces/join',headers=b,json={'code':code}); assert joined.status_code==200,joined.text
    h=headers(joined.json()['token']); assert client.get('/api/auth/me',headers=h).json()['role']=='viewer'
    assert client.post('/api/transactions',headers=h,json={'date':'2026-01-01','order_id':'X','product':'X','quantity':1,'unit_price':1}).status_code==403
    assert client.post('/api/workspaces/join',headers=b,json={'code':code}).status_code==404
    assert len(client.get('/api/team',headers=a).json())==2
    assert client.get('/api/dashboard',headers=h).status_code==200

def test_churn_model():
    h=headers(client.post('/api/auth/demo').json()['token']); r=client.get('/api/churn',headers=h); assert r.status_code==200,r.text
    d=r.json(); assert d['customers'] and 0<=d['metrics']['pr_auc']<=1 and all(0<=x['probability']<=100 for x in d['customers'])
