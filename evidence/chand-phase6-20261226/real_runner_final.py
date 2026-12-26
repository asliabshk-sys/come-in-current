"""Isolated actual Mongo & local HTTP regression; generates credentials in memory only.
Run from workspace root with local application and Git checkout. Never target production.
"""
import os, sys, secrets, subprocess, time, re, tempfile, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from pymongo import MongoClient
import requests

root=Path.cwd()
logs=root/'phase6-logs'; source=root/'recovered'; repo=root/'come-in-current'
mongo=next((root/'mongo-bin').glob('*/bin/mongod'))
rootdb=Path(tempfile.mkdtemp(prefix='phase6-db-',dir=root/'phase6-mongo'))
baseenv={'HOME':os.environ['HOME'],'PATH':os.environ['PATH'],'PYTHONPATH':f'{source}:{source/"backend"}',
         'APP_ENV':'test','CHAND_PREMIUM_TEST_GRANTS':'1','CHAND_FAMILY_MEMBER_LIMIT':'6',
         'MONGO_URL':'mongodb://127.0.0.1:27037/?replicaSet=chandphase6','CHAND_FAMILY_NOTICE_INTERVAL_SECONDS':'0',
         'JWT_SECRET':secrets.token_hex(32),'ADMIN_EMAIL':'phase6-admin@example.com','ADMIN_PASSWORD':secrets.token_hex(24),
         'CORS_ORIGINS':'http://127.0.0.1:8767','COMEIN_AI_PROVIDER':'','COMEIN_AI_API_KEY':'','COMEIN_AI_MODEL':'',
         'COMEIN_RUN_LOCAL_PAYMENT_TESTS':'0','MONGO_SERVER_SELECTION_TIMEOUT_MS':'5000',
         'NO_PROXY':'127.0.0.1,localhost'}
def run_case(name, old_path, db, limit=6, worker=0, serve=True):
    env={**baseenv,'DB_NAME':db,'CHAND_FAMILY_MEMBER_LIMIT':str(limit),'CHAND_FAMILY_NOTICE_INTERVAL_SECONDS':str(worker)}
    server=None
    spa=None
    if name=="browser-family":
        class SPA(SimpleHTTPRequestHandler):
            def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(source/"frontend/dist"),**kwargs)
            def do_GET(self):
                if not Path(self.translate_path(self.path)).is_file() and "." not in self.path.split("/")[-1]:
                    self.path="/index.html"
                return super().do_GET()
            def log_message(self,*args):pass
        spa=ThreadingHTTPServer(("127.0.0.1",8767),SPA)
        threading.Thread(target=spa.serve_forever,daemon=True).start()
    if serve:
        f=open(logs/f'{name}-backend.log','w')
        server=subprocess.Popen([sys.executable,'-m','uvicorn','server:app','--host','127.0.0.1','--port','8766','--no-access-log'],cwd=source/'backend',env=env,stdout=f,stderr=subprocess.STDOUT)
        for _ in range(90):
            if server.poll() is not None: raise RuntimeError(f'{name} backend exit {server.returncode}')
            try:
                resp=requests.get('http://127.0.0.1:8766/openapi.json',timeout=2)
                if resp.status_code==200: break
            except requests.RequestException: pass
            time.sleep(1)
        else: server.terminate();raise RuntimeError('Backend readiness timeout')
    try:
        text=(repo/old_path).read_text()
        text=re.sub(r'http://127\.0\.0\.1:83\d\d/api','http://127.0.0.1:8766/api',text)
        text=text.replace('mongodb://127.0.0.1:27018/?replicaSet=rs0',baseenv['MONGO_URL'])
        text=re.sub(r'comein_disposable_family_(?:completion_acceptance_api|completion_release_api|evidence_api)',db,text)
        text=text.replace('@fixture.example','@example.com')
        if name=="browser-family":
            text=text.replace("http://127.0.0.1:8365","http://127.0.0.1:8767")
            text=text.replace('executable_path="/usr/bin/chromium"',f'executable_path={str(root/"phase6-browser/chromium")!r}')
            text=text.replace('b = browser.new_page(viewport=view)', 'b = browser.new_page(viewport=view)\n    for page in (a,b):\n        page.route("**/*", lambda route: route.continue_() if route.request.url.startswith(("http://127.0.0.1:8766/", "http://127.0.0.1:8767/")) else route.abort())')
        fixture=logs/f'{name}-fixture.py';fixture.write_text(text)
        out=logs/f'{name}.log'
        with out.open('w') as dest:
            result=subprocess.run([sys.executable,str(fixture)],env=env,cwd=source,stdout=dest,stderr=subprocess.STDOUT,timeout=180)
        print(f'{name}: exit={result.returncode}',flush=True)
        if result.returncode==0: print(out.read_text().strip()[-500:],flush=True)
    finally:
        if server:
            server.terminate()
            try: server.wait(timeout=12)
            except subprocess.TimeoutExpired: server.kill(); server.wait()
            f.close()
        if spa:
            spa.shutdown()
            spa.server_close()
def main():
    with (logs/'mongo-live.log').open('w') as dest:
        process=subprocess.Popen([str(mongo),'--dbpath',str(rootdb),'--bind_ip','127.0.0.1','--port','27037','--replSet','chandphase6','--nounixsocket','--setParameter','diagnosticDataCollectionEnabled=false','--wiredTigerCacheSizeGB','0.25'],stdout=dest,stderr=subprocess.STDOUT)
        try:
            c=MongoClient('mongodb://127.0.0.1:27037/?directConnection=true',serverSelectionTimeoutMS=1000)
            for i in range(30):
                if process.poll() is not None: raise RuntimeError(f'mongod exit {process.returncode}')
                try: c.admin.command('ping');break
                except Exception:time.sleep(1)
            else: raise RuntimeError('Local Mongo ping timeout')
            print('MongoDB ping PASS',flush=True)
            c.admin.command('replSetInitiate',{'_id':'chandphase6','members':[{'_id':0,'host':'127.0.0.1:27037'}]})
            for _ in range(40):
                if c.admin.command('hello').get('isWritablePrimary'):break
                time.sleep(1)
            else:raise RuntimeError('Replica primary unavailable')
            print('Replica PRIMARY PASS',flush=True)
            c.close()
            c=MongoClient(baseenv['MONGO_URL'],serverSelectionTimeoutMS=5000)
            hello=c.admin.command('hello')
            assert hello.get('logicalSessionTimeoutMinutes') and hello.get('isWritablePrimary')
            db=c.chand_phase6_readiness
            db.create_collection('probe')
            with c.start_session() as s:
                with s.start_transaction():db.probe.insert_one({'_id':'commit'},session=s)
            with c.start_session() as s:
                s.start_transaction();db.probe.insert_one({'_id':'rollback'},session=s);s.abort_transaction()
            assert db.probe.count_documents({'_id':'commit'})==1 and db.probe.count_documents({'_id':'rollback'})==0
            print('Actual committed document + rolled-back document verified PASS',flush=True)
            for args in [
              ('qr-consent','evidence/chand-family-account-release-20261203/qr_and_consent.py','chand_phase6_qr',3,0,True),
              ('refund-periods','evidence/chand-family-remaining-work-20261203/refund_periods.py','chand_phase6_refunds',6,0,True),
              ('deletion-worker','evidence/chand-family-account-release-20261203/deletion_and_worker.py','chand_phase6_deletion',6,1,True),
              ('notice-rollback','evidence/chand-family-account-release-20261203/notice_failure.py','chand_phase6_notice',6,0,False),
              ('accounting-live',logs/'accounting_catalogue_live.py','chand_phase6_extended',6,0,True),
              ('browser-family','evidence/chand-family-account-release-20261203/browser-final.py','chand_phase6_browser',6,0,True),
            ]:
                try:run_case(*args)
                except Exception as exc:print(f'{args[0]} error: {type(exc).__name__}: {exc}',flush=True)
        finally:
            process.terminate()
            try:process.wait(timeout=20)
            except subprocess.TimeoutExpired:process.kill();process.wait()
if __name__=='__main__':main()
