"""Run only against the local disposable replica set used in integration.py."""
import asyncio
from datetime import datetime, timedelta, timezone
from uuid import uuid4
from zoneinfo import ZoneInfo

from bson import ObjectId
from fastapi import FastAPI
import httpx
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import OperationFailure

from chand_family import family_router


async def main():
    client = AsyncIOMotorClient("mongodb://127.0.0.1:27018/?replicaSet=rs0")
    db = client["comein_disposable_family_completion_release_api"]
    uid = f"notice-fixture-{uuid4().hex}"
    family_id = ObjectId()
    now = lambda: datetime.now(timezone.utc)
    month = now().astimezone(ZoneInfo("Asia/Kolkata")).strftime("%Y-%m")
    user = {"id": uid}
    fail = True

    async def active():
        return user

    async def unrestricted(*_):
        pass

    async def summary(*_, **__):
        return {"supported_spending_paise": 100, "supported_refunds_paise": 0, "included_orders": 1}

    async def transaction(callback):
        async with await client.start_session() as session:
            async with session.start_transaction():
                await callback(session)
                if fail:
                    raise OperationFailure("Fixture failure before commit")

    app = FastAPI()
    app.include_router(family_router(
        lambda: db, active, active, now, lambda value: value, summary,
        lambda _: (now().replace(day=1), now()), unrestricted, transaction,
    ))
    assert await db.chand_premium_families.insert_one({
        "_id": family_id, "status": "active", "revision": 1, "threshold_percent": 50,
        "budgets": {month: 100}, "members": [{"id": uid, "user_id": uid, "role": "admin",
                                           "sharing_since": now(), "budget_alerts": True}],
    })
    await db.chand_premium_entitlements.insert_one({"_id": uid, "status": "active", "expires_at": now() + timedelta(days=1)})
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://local-test") as session:
            path = f"/family/reports/{month}"
            response = await session.get(path)
            assert response.status_code == 503, response.text
            assert await db.notifications.count_documents({"user_id": uid}) == 0
            assert "notice_serial" not in await db.chand_premium_families.find_one({"_id": family_id})
            fail = False
            response = await session.get(path)
            assert response.status_code == 200, response.text
            assert await db.notifications.count_documents({"user_id": uid}) == 1
    finally:
        await db.notifications.delete_many({"user_id": uid})
        await db.chand_premium_entitlements.delete_one({"_id": uid})
        await db.chand_premium_families.delete_one({"_id": family_id})
        client.close()
    print("PASS injected pre-commit MongoDB failure returns 503, transaction rolls back, retry records one in-app notification")


asyncio.run(main())
