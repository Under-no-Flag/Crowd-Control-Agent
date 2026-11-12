"""Hosted Baidu body API transport; never save or print credentials/tokens."""
import base64,json,time
from pathlib import Path
import requests

class BaiduBodyClient:
    def __init__(self,root):
        env={}
        for line in (Path(root)/'.dev.env').read_text(encoding='utf-8-sig').splitlines():
            line=line.strip()
            if not line or line.startswith('#') or '=' not in line:continue
            k,v=line.removeprefix('export ').split('=',1);env[k.strip().lower()]=v.strip().strip('\"\'')
        self.secrets=[env.get('baidu_client_id'),env.get('baidu_client_secret')]
        if not all(self.secrets):raise RuntimeError('Baidu credentials missing')
        self.session=requests.Session()
        try:
            r=self.session.post('https://aip.baidubce.com/oauth/2.0/token',data=dict(grant_type='client_credentials',client_id=self.secrets[0],client_secret=self.secrets[1]),timeout=30);auth=r.json()
        except (requests.RequestException,ValueError):raise RuntimeError('Baidu authentication transport failed') from None
        token=auth.get('access_token')
        if not token:raise RuntimeError('Baidu authentication denied')
        self.secrets.append(token)
    def clean(self,value):
        if isinstance(value,dict):return {k:self.clean(v) for k,v in value.items() if k.lower() not in ['access_token','refresh_token','client_secret','client_id']}
        if isinstance(value,list):return [self.clean(v) for v in value]
        if isinstance(value,str):
            for secret in self.secrets:value=value.replace(secret,'[REDACTED]')
        return value
    def count(self,path,area=None):
        payload=dict(image=base64.b64encode(Path(path).read_bytes()).decode(),show='false')
        if area:payload['area']=area
        started=time.monotonic()
        try:
            r=self.session.post('https://aip.baidubce.com/rest/2.0/image-classify/v1/body_num',params={'access_token':self.secrets[-1]},data=payload,timeout=45);data=self.clean(r.json())
        except (requests.RequestException,ValueError):return dict(success=False,error='Transport failure; request outcome unknown; not retried')
        return dict(success=r.status_code==200 and 'error_code' not in data,http_status=r.status_code,latency_s=round(time.monotonic()-started,4),response=data)
    def close(self):self.session.close()
