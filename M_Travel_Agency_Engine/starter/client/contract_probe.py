"""Executable HTTP check of the original Location DTO and status conventions."""
import argparse, requests

def main():
    p=argparse.ArgumentParser();p.add_argument('--base',default='http://127.0.0.1:8080'); args=p.parse_args()
    s=requests.Session();s.headers['Content-Type']='application/json'
    record={'country':'Bulgaria','city':'Sofia','street':'Vitosha','number':'12','imageUrl':'https://example.test/location.jpg'}
    r=s.post(args.base+'/locations',json=record,timeout=8);r.raise_for_status()
    assert r.status_code==200
    ident=r.json()['id']; print('Created location:',ident)
    assert isinstance(s.get(args.base+'/locations',timeout=8).json(),list)
    updated={**record,'id':ident,'city':'Plovdiv'}
    assert s.put(args.base+'/locations',json=updated,timeout=8).status_code==200
    assert s.get(args.base+'/locations/'+str(ident),timeout=8).json()['city']=='Plovdiv'
    deleted=s.delete(args.base+'/locations/'+str(ident),timeout=8)
    assert deleted.status_code==200 and deleted.json() is True
    print('Original Location contract: PASS')
if __name__=='__main__': main()
