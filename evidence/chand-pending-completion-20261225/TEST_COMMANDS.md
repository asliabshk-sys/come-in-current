# Reproduce local testing
In recovered application root after all ordered patches, prepare an isolated Python environment from backend requirements (the unavailable Emergent package is an explicit environment blocker, not removed from requirements). Add pypdf and zxing-cpp for report/QR tests. Use only disposable/test config: APP_ENV=test, MONGO_URL pointed at localhost disposable replica set, DB_NAME unique, random synthetic JWT secret, local CORS, disabled live payment/provider flags. Never load production .env. Run:
```sh
PYTHONPATH="$PWD:$PWD/backend" python -m pytest -q -n0 backend/tests/test_chand*.py backend/tests/test_catalogue_chand_adapter.py backend/tests/test_provider_adapter_contracts.py
PYTHONPATH="$PWD:$PWD/backend" python -m pytest -q backend/tests --ignore=backend/tests/test_batch_5task_runtime.py --ignore=backend/tests/test_iter_notifications_admin_measured.py --ignore=backend/tests/test_preview_runtime_e2e.py --ignore=backend/tests/test_task5_live_mongo_transactions.py
cd frontend
corepack yarn install --frozen-lockfile --ignore-scripts
npm run typecheck
./node_modules/.bin/eslint src/lib/chand-shopping.ts app/chand.tsx 'app/(tabs)/_layout.tsx' 'app/(tabs)/chand-ai.tsx'
node scripts/test-chand-shopping.cjs
node scripts/test-chand-party-planner.cjs
EXPO_OFFLINE=1 EXPO_NO_TELEMETRY=1 npm run build:web
```
The excluded runtime modules are NOT passed; require real disposable DB/backend and synthetic seeded users. Build is not browser interaction/native acceptance. No irreversible actions.
