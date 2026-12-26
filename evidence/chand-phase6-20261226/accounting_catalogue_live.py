"""Actual local HTTP/replica-set tests, synthetic fixtures only, fail closed on target."""
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from uuid import uuid4
from zoneinfo import ZoneInfo
from bson import ObjectId
from pymongo import MongoClient
import requests

URI = os.environ["MONGO_URL"]; NAME = os.environ["DB_NAME"]
assert URI == "mongodb://127.0.0.1:27037/?replicaSet=chandphase6" and NAME == "chand_phase6_extended"
assert os.environ["APP_ENV"] == "test"
API = "http://127.0.0.1:8766/api"
client = MongoClient(URI); db = client[NAME]
assert client.admin.command("hello")["setName"] == "chandphase6"
def call(method,path,token=None,body=None,status=200):
    response=requests.request(method, API+path, headers={"Authorization":"Bearer "+token} if token else {},
                              json=body,timeout=20)
    assert response.status_code==status,(path,response.status_code) # avoid dumping secrets
    return response.json()
admin=call("POST","/auth/login",body={"email":os.environ["ADMIN_EMAIL"],"password":os.environ["ADMIN_PASSWORD"]})["token"]
user=call("POST","/auth/register",body={"email":f"{uuid4().hex}@example.com","name":"Synthetic accounting","password":uuid4().hex})
uid=user["user"]["id"]; token=user["token"]; base="/chand/premium/family"
call("PUT","/chand/premium/test-entitlements/"+uid,admin,{"status":"active"})
call("POST",base,token,{"name":"Synthetic records"},201)
call("PUT",base+"/preferences",token,{"share_totals":True,"use_shared_list":True})
call("PUT",base+"/category-consent",token,{"enabled":True})
call("PUT",base+"/product-consent",token,{"enabled":True})
month=datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%Y-%m")
product_id=str(ObjectId())
def report():return call("GET",base+"/reports/"+month,token)
def seed(capture_id=None, *, session=None, status="delivered", total=10, line=None,
         recorded_refunds=None, coupon=None, refunded=0, reward=None):
    oid=ObjectId(); created=datetime.now(timezone.utc)
    item=line or {"qty":1,"price":total,"line_total":total,"product_id":product_id,"category_id":"grains","name":"Synthetic rice"}
    order={"_id":oid,"customer_id":uid,"status":status,"total":total,"paid_at":created,"payment_method":"online_razorpay",
           "payment_status":"paid","items":[item],"refunded_amount_paise":refunded}
    if reward is not None:order["reward_discount"]=reward
    if coupon:
        order.update({"coupon_code":"C","coupon_discount":5,"coupon_redemption":{
            "redemption_id":str(oid),"state":"spent","code":"C","discount_paise":500,
            "item_discount_paise":{"0":500},"item_value_paise":{"0":9000},"item_quantities":{"0":3},
            "partially_released_quantities":{"0":len(recorded_refunds or [])}}})
    db.orders.insert_one(order,session=session)
    pay={"customer_id":uid,"order_id":str(oid),"amount":total,"currency":"INR","gateway":"razorpay",
         "gateway_payment_id":capture_id or uuid4().hex,"gateway_order_id":uuid4().hex,"status":"paid",
         "refunded_amount_paise":refunded,"provider_refunds":recorded_refunds or {}}
    db.grocery_payments.insert_one(pay,session=session)
    if coupon:
        for i,entry in enumerate(recorded_refunds.values()):
            db.financial_audit.insert_one({"_id":f"coupon-partial:grocery:{oid}:{entry['id']}",
                "action":"coupon_partial_line_allocation","order_id":str(oid),"order_kind":"grocery","coupon_code":"C",
                "refund_id":entry["id"],"line_indexes":["0"],"quantities":{"0":1},"include_tax":False,
                "created_at":created+timedelta(milliseconds=i+1)},session=session)
    return oid
assert report()["supported_spending_paise"]==0
capture=uuid4().hex
with client.start_session() as s:
    with s.start_transaction():seed(capture,session=s)
assert report()["supported_spending_paise"]==1000
with client.start_session() as s:
    with s.start_transaction():seed(capture,session=s)
conflict=report(); assert conflict["supported_spending_paise"]==0
assert sum(x["excluded_review_orders"] for x in conflict["members"])==2
print("PASS duplicate capture across two stored receipts excluded; both persisted for review")
# The source payment records for independent orders and their matching order
# snapshots are inserted atomically in real Mongo transactions.
def write():
    with client.start_session() as s:
        with s.start_transaction():seed(session=s)
with ThreadPoolExecutor(2) as pool:
    futures=[pool.submit(write) for _ in range(2)]
    for task in futures:task.result()
assert report()["supported_spending_paise"]==2000
with client.start_session() as s:
    s.start_transaction(); rolled=seed(session=s);s.abort_transaction()
assert db.orders.find_one({"_id":rolled}) is None
assert db.grocery_payments.count_documents({"order_id":str(rolled)})==0
assert report()["supported_spending_paise"]==2000
seed(status="cancelled")
assert report()["supported_spending_paise"]==2000
print("PASS concurrent independent settled receipts counted once, cancelled receipt excluded, atomic rollback leaves both collections unchanged")
seed(reward=1)
r=report(); assert r["supported_spending_paise"]==3000 and r["product_unattributed_paise"]==1000
print("PASS reward-funded receipt included in supported total but unallocated at product level")
line={"qty":3,"price":30,"line_total":90,"product_id":product_id,"category_id":"grains","name":"Synthetic rice"}
refunds={f"full-{i}":{"id":f"full-{i}","status":"processed","amount":v} for i,v in enumerate([2833,2833,2834])}
seed(total=85,line=line,recorded_refunds=refunds,coupon=True,refunded=8500)
r=report();assert r["supported_spending_paise"]==3000 and r["supported_refunds_paise"]==8500
# Same provider refund ID under two map keys is invalid even if sum agrees.
seed(total=10,recorded_refunds={"a":{"id":"dup","status":"processed","amount":100},
                               "b":{"id":"dup","status":"processed","amount":100}},refunded=200)
r=report();assert r["supported_spending_paise"]==3000 and r["supported_refunds_paise"]==8500
print("PASS full refund current period, duplicate refund cannot contribute credit, totals unchanged")
# Fresh actual catalogue matching with Indic script and unapproved/unavailable exclusions.
approved=str(db.shops.insert_one({"name":"Synthetic approved shop","status":"approved","category":"grocery"}).inserted_id)
hidden=str(db.shops.insert_one({"name":"Synthetic hidden shop","status":"pending","category":"grocery"}).inserted_id)
for language,query,word in [("en","1 kg sugar","sugar"),("hi","एक किलो चीनी","चीनी"),
                            ("en","ek kilo cheeni","cheeni"),("pa","ਇੱਕ ਕਿਲੋ ਖੰਡ","ਖੰਡ")]:
    good=str(db.products.insert_one({"name":word,"shop_id":approved,"available":True,"stock":4,"price":42,"unit":"1 kg"}).inserted_id)
    bad=str(db.products.insert_one({"name":word,"shop_id":hidden,"available":True,"stock":4,"price":1}).inserted_id)
    empty=str(db.products.insert_one({"name":word,"shop_id":approved,"available":True,"stock":0,"price":1}).inserted_id)
    data=call("POST","/assistant/context",token,{"query":query,"language":language})
    ids={x["id"] for x in data["products"]}
    assert good in ids and bad not in ids and empty not in ids,(language,ids)
    assert next(p for p in data["products"] if p["id"]==good)["price_inr"]==42
    assert data["answer"] is None and data["ai_provider"]=="not_configured"
unknown=call("POST","/assistant/context",token,{"query":"unfindable_synthetic_xyz123","language":"en"})
assert unknown["products"]==[] and unknown["answer"] is None
print("PASS actual Mongo catalogue EN/HI/Hinglish/PA full words, approved/stock filtering, exact recorded price and no invented answer")
