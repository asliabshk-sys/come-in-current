# Chand AI Phase 1 — 2 December 2026

**PARTIALLY COMPLETED.** The text-only interface and navigation are implemented. The original crescent shopping mascot is still required to finish the visual match. The uploaded text and the inline composite were available for design review. The workspace did not contain a downloadable copy of the original artwork for an exact crop. The existing Feather crescent serves as a temporary icon on the screen and classic tabs. The iOS native-tabs branch uses its existing system-symbol mechanism.

## Implementation

- **COMPLETED — Navigation on web.** Home, Categories, Search, Cart, Chand AI and Account use the existing Expo Router tab layout. Chand AI opens a dedicated screen between Cart and Account with a green-yellow highlight on classic tabs. Existing `/chand` links and order-support parameters continue to use the same screen. The iOS native-tabs route is wired and type-checked. Physical native layout is unverified.
- **COMPLETED — Text interface.** Gradient and subtle wave, Hindi-first empty state, expandable options, input pinned below the scroll area, distinct user and assistant bubbles, loading, retry, and bounded history. The composer accepts up to the existing API's 300-character limit. Camera, image upload and microphone controls are absent from this screen.
- **COMPLETED — Optional actions.** Stock and price, general questions, alternatives, budget and shopping list actions prepare editable prompts. List saving and loading use existing local storage. The overflow exposes existing support, role prompts and party planning.
- **PARTIALLY COMPLETED — Language.** Hindi, English, Hinglish and Punjabi update the main interface and persist in a Chand-specific preference. The selector uses a supported saved application language as its fallback, then Hindi. The existing API accepts Hindi, English and Punjabi codes. Hinglish keeps the Romanized interface and uses the English API code because the existing endpoint has no separate Hinglish code. A hosted provider response was outside the local verification run.
- **BLOCKED — Original mascot.** An original mascot PNG or a downloadable reference image is needed for exact use of the approved artwork.

## Files

Created application files are `frontend/app/(tabs)/chand-ai.tsx` and `frontend/src/lib/chand-ui-copy.ts`. Modified application files are `frontend/app/(tabs)/_layout.tsx` and `frontend/app/chand.tsx`. Five existing frontend contract-test modules were updated to assert the approved text-only behavior, localization scope, retry handling and continued API reuse. Restaurant Mode, the theme and unrelated screens remain on their existing source. No dependency or backend runtime change was introduced.

Apply [the Phase 1 source patch](../../patches/chand-ai-text-ui-phase1.patch) after [the coupon campaign patch order](../task-9-final/coupon-master-campaign-20261128/final-patch-order.txt), starting with the same sanitized archive.

## Verification

- TypeScript and targeted ESLint passed for the changed frontend files.
- The 67 Chand, frontend and customer-support contract tests and 11 party-planner assertions passed. The first broader run found a legacy assertion requiring a photo control. The assertion was updated for the approved text-only interface.
- Expo web export passed.
- Headless Chromium targeted 320×568, 390×844 and 430×932. The browser test exercises tab order and route transitions, collapsed options and close, all four languages, persisted language, text chat against the local API, failure and retry without duplicate messages, and saving then reloading the shopping list. The catalogue data was synthetic. [Browser result](browser.log)
- Native Android and iOS device layouts and on-screen keyboards were outside the verification performed.

The browser script expects Expo web on port 8317 with the existing test API on port 8316 and the local fixture product named `Chand fixture rice` in an approved shop. A configured AI provider is unnecessary for the real catalogue integration check. [Browser test](browser.py)
