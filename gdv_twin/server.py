"""Ingress-only, admin-validated GDV application. No generic proxy."""
import http.server, json, os, secrets, re, threading, time, math
from urllib.error import HTTPError, URLError
from pathlib import Path
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parent
DATA=Path(os.environ.get('GDV_DATA','/data'))
DEMO=os.environ.get('GDV_DEMO')=='1'
TOKEN=os.environ.get('SUPERVISOR_TOKEN','')
BASE='http://supervisor/core/api/'
CSRF=secrets.token_urlsafe(32)
DOMAINS={'light','switch','fan','climate','cover','media_player','sensor','binary_sensor','camera','scene','script'}
KINDS={'downlight','tube','led','fan','cassette','ac','heater','vent','cover','tv','sensor','camera','switch'}
ENTITY=re.compile(r'^[a-z_]+\.[a-z0-9_]+$')
LOCK=threading.RLock()
DEFAULT=json.loads((ROOT/'fixtures.json').read_text())
class NoRedirect(HTTPRedirectHandler):
 def redirect_request(self,*a,**k): return None
opener=build_opener(ProxyHandler({}),NoRedirect())
admin_cache=(0,set())
def core(path,payload=None):
 if not TOKEN: raise RuntimeError('Core API chưa sẵn sàng')
 req=Request(BASE+path,data=None if payload is None else json.dumps(payload).encode(),headers={'Authorization':'Bearer '+TOKEN,'Content-Type':'application/json'})
 try:
  with opener.open(req,timeout=15) as r:
   body=r.read(64_000_001)
   if len(body)>64_000_000:raise RuntimeError('Dữ liệu Core API quá lớn (>64 MB)')
   return json.loads(body)
 except HTTPError as e:raise RuntimeError('Core API HTTP '+str(e.code)) from None
 except URLError:raise RuntimeError('Không kết nối được Core API') from None
 except json.JSONDecodeError:raise RuntimeError('Core API trả JSON không hợp lệ') from None
def admins():
 global admin_cache
 with LOCK:
  if time.monotonic()-admin_cache[0]<15:return admin_cache[1]
  import websocket
  ws=websocket.create_connection('ws://supervisor/core/websocket',timeout=5,suppress_origin=True)
  try:
   if json.loads(ws.recv()).get('type')!='auth_required':raise RuntimeError()
   ws.send(json.dumps({'type':'auth','access_token':TOKEN}))
   if json.loads(ws.recv()).get('type')!='auth_ok':raise RuntimeError()
   ws.send(json.dumps({'id':1,'type':'config/auth/list'}))
   result=json.loads(ws.recv())
   if not result.get('success'):raise RuntimeError()
   allowed={u['id'] for u in result['result'] if u.get('is_active') and not u.get('system_generated') and (u.get('is_owner') or u.get('is_admin') or 'system-admin' in u.get('group_ids',[]))}
   admin_cache=(time.monotonic(),allowed)
   return allowed
  finally:ws.close()
def valid_entity(e):return isinstance(e,str) and len(e)<200 and ENTITY.fullmatch(e) and e.split('.')[0] in DOMAINS
def validate(data):
 if not isinstance(data,list) or len(data)>250:raise ValueError('Bố trí không hợp lệ')
 ids=set()
 for f in data:
  if not isinstance(f,dict) or set(f)!={'id','name','kind','room','group','p','size','angle','entity','source'}:raise ValueError('Trường dữ liệu không hợp lệ')
  for k in ['id','name','group','source','entity']:
   if not isinstance(f[k],str) or len(f[k])>200:raise ValueError('Tên quá dài')
  if not f['id'] or f['id'] in ids:raise ValueError('ID trùng')
  ids.add(f['id'])
  if f['kind'] not in KINDS or type(f['room']) is not int or not 0<=f['room']<8:raise ValueError('Loại/phòng sai')
  if f['entity'] and not valid_entity(f['entity']):raise ValueError('Entity sai')
  if not isinstance(f['p'],list) or len(f['p'])!=3:raise ValueError('Tọa độ sai')
  for v,(lo,hi) in zip(f['p'],[(-1,13),(0,3.3),(-9,1)]):
   if type(v) not in (int,float) or not math.isfinite(v) or not lo<=v<=hi:raise ValueError('Tọa độ ngoài mô hình')
  for k,lo,hi in [('size',.02,5),('angle',-360,360)]:
   v=f[k]
   if type(v) not in (int,float) or not math.isfinite(v) or not lo<=v<=hi:raise ValueError(k)
 return data
def layout():
 with LOCK:
  path=DATA/'layout.json'
  return validate(json.loads(path.read_text())) if path.exists() else DEFAULT
def save(data):
 validate(data)
 with LOCK:
  DATA.mkdir(parents=True,exist_ok=True)
  tmp=DATA/'layout.tmp'
  tmp.write_text(json.dumps(data,ensure_ascii=False));os.replace(tmp,DATA/'layout.json')
def states():
 response=core('states')
 fields={'friendly_name','brightness','temperature','current_temperature','hvac_modes','hvac_action','percentage','current_position','unit_of_measurement','device_class','supported_features','supported_color_modes','color_mode','color_temp_kelvin','min_color_temp_kelvin','max_color_temp_kelvin','color_temp','min_mireds','max_mireds','rgb_color','effect','effect_list'}
 return [{'entity_id':s['entity_id'],'state':s['state'],'attributes':{k:v for k,v in s.get('attributes',{}).items() if k in fields}} for s in response if valid_entity(s.get('entity_id'))]
def action(data):
 if not isinstance(data,dict):raise ValueError('Sai lệnh')
 eid=data.get('entity');op=data.get('action');v=data.get('value')
 if not valid_entity(eid) or eid not in {f['entity'] for f in layout()}:raise ValueError('Chỉ điều khiển entity đã lưu trong bản đồ')
 d=eid.split('.')[0];params={'entity_id':eid}
 allowed={'light':{'turn_on','turn_off','brightness','rgb_color','color_temp_kelvin','effect'},'switch':{'turn_on','turn_off'},'fan':{'turn_on','turn_off','percentage'},'climate':{'turn_off','turn_on','temperature'},'cover':{'open_cover','close_cover','stop_cover','position'},'media_player':{'turn_on','turn_off'}}
 if not isinstance(op,str) or op not in allowed.get(d,set()):raise ValueError('Lệnh không được hỗ trợ')
 service=op
 if d=='light' and op in ('brightness','rgb_color','color_temp_kelvin','effect'):
  # Verify current capability using only this already-mapped entity.
  obj=core('states/'+eid)
  if obj.get('state') in ('unknown','unavailable'):raise ValueError('Đèn hiện không khả dụng')
  a=obj.get('attributes',{})
  listed=a.get('supported_color_modes')
  modes=set(listed) if isinstance(listed,list) else set()
  rgb_modes={'rgb','rgbw','rgbww','hs','xy'}
  features=a.get('supported_features',0)
  if type(features) is not int:features=0
  if op=='brightness':
   if not (modes & (rgb_modes|{'brightness','color_temp','white'}) or not modes and (type(a.get('brightness')) in (int,float) or features&1)):raise ValueError('Đèn không hỗ trợ chỉnh độ sáng')
  elif op=='rgb_color':
   if not (modes & rgb_modes or not modes and isinstance(a.get('rgb_color'),list)):raise ValueError('Đèn không hỗ trợ đổi màu')
   if not isinstance(v,list) or len(v)!=3 or any(type(x) is not int or not 0<=x<=255 for x in v):raise ValueError('Màu RGB không hợp lệ')
   service='turn_on';params['rgb_color']=v
  elif op=='color_temp_kelvin':
   if not ('color_temp' in modes or not modes and (a.get('color_temp_kelvin') is not None or a.get('color_temp') is not None or features&2)):raise ValueError('Đèn không hỗ trợ nhiệt độ màu')
   def number(x):return type(x) in (int,float) and math.isfinite(x) and x>0
   lo=a.get('min_color_temp_kelvin');hi=a.get('max_color_temp_kelvin')
   if not number(lo):lo=math.ceil(1_000_000/a['max_mireds']) if number(a.get('max_mireds')) else 1000
   if not number(hi):hi=math.floor(1_000_000/a['min_mireds']) if number(a.get('min_mireds')) else 20000
   if type(v) is not int or not max(1000,lo)<=v<=min(20000,hi):raise ValueError('Nhiệt độ màu ngoài dải hỗ trợ của đèn')
   service='turn_on';params['color_temp_kelvin']=v
  elif op=='effect':
   effects=a.get('effect_list')
   if not isinstance(v,str) or not v or len(v)>200 or not isinstance(effects,list) or v not in effects:raise ValueError('Hiệu ứng không nằm trong danh sách HA')
   service='turn_on';params['effect']=v
 if op in ('brightness','percentage','position','temperature'):
  lo,hi=(16,32) if op=='temperature' else (0,100)
  if type(v) not in (int,float) or not math.isfinite(v) or not lo<=v<=hi:raise ValueError('Giá trị sai')
  service,key={'brightness':('turn_on','brightness_pct'),'percentage':('set_percentage','percentage'),'position':('set_cover_position','position'),'temperature':('set_temperature','temperature')}[op]
  params[key]=v
 return core('services/'+d+'/'+service,params)
class Handler(http.server.BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def send(self,status,value,mime='application/json'):
  b=value if isinstance(value,bytes) else json.dumps(value,ensure_ascii=False).encode()
  self.send_response(status);self.send_header('Content-Type',mime+'; charset=utf-8');self.send_header('Content-Length',str(len(b)))
  self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff')
  self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; connect-src 'self'; base-uri 'none'; form-action 'none'")
  self.end_headers();self.wfile.write(b)
 def permitted(self):
  if DEMO:return self.client_address[0]=='127.0.0.1'
  if self.client_address[0]!='172.30.32.2':return False
  uid=self.headers.get('X-Remote-User-Id')
  if not uid:return False
  try:return uid in admins()
  except Exception:return False
 def route(self,post=False):
  if not self.permitted():return self.send(403,{'error':'Cần tài khoản quản trị HA qua Ingress. Không xác minh được quyền.'})
  p=urlsplit(self.path).path
  try:
   if not post:
    if p in ('/','/index.html'):return self.send(200,(ROOT/'index.html').read_bytes(),'text/html')
    if p=='/api/layout':return self.send(200,{'fixtures':layout(),'csrf':CSRF,'demo':DEMO})
    if p=='/api/states':return self.send(200,{'states':[] if DEMO else states(),'demo':DEMO})
   else:
    if self.headers.get('X-GDV-CSRF')!=CSRF or self.headers.get('Content-Type')!='application/json':return self.send(403,{'error':'Yêu cầu không hợp lệ'})
    n=int(self.headers.get('Content-Length','0'))
    if not 0<n<250000:raise ValueError('Dung lượng sai')
    obj=json.loads(self.rfile.read(n))
    if p=='/api/layout':save(obj);return self.send(200,{'ok':True})
    if p=='/api/action':
     if DEMO:raise ValueError('Chế độ demo không gửi lệnh HA')
     action(obj);return self.send(200,{'ok':True})
   return self.send(404,{'error':'Không tìm thấy'})
  except (ValueError,TypeError,KeyError) as e:return self.send(400,{'error':str(e)})
  except RuntimeError as e:return self.send(503,{'error':str(e)})
  except Exception as e:
   print('GDV API error:',type(e).__name__,flush=True)
   return self.send(503,{'error':'HA hoặc dữ liệu chưa sẵn sàng ('+type(e).__name__+')'})
 def do_GET(self):self.route()
 def do_POST(self):self.route(True)
if __name__=='__main__':
 print('GDV V6 ready (demo)' if DEMO else 'GDV V6 ready (Ingress only)')
 http.server.ThreadingHTTPServer(('127.0.0.1' if DEMO else '0.0.0.0',int(os.environ.get('GDV_PORT','8099'))),Handler).serve_forever()
