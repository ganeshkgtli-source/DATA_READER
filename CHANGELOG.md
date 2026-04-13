# Token Refresh Fix - CHANGELOG

## Changes Applied (2026-04-13)

### frontend/src/api/api.js (Primary Fix)
- **Disabled aggressive 50s proactive refresh timer** → no more spam calls leading to 401 on expiry.
- **Added refreshFails counter** (localStorage, max 3 fails) → graceful handling of transient/network errors; logout only on persistent failure.
- **refreshAccessToken():** Now uses `api.post()` (consistent with interceptors), returns success/fail promise.
- **New validateSession() exported** → checks `/profile/`, auto-refreshes if 401, starts **conservative 5min backup timer** only on valid session.
- **Reactive interceptor:** No auto-logout; retries only if refresh succeeds.
- **Exported:** `logout()`, `validateSession()`, `startRefreshTimer()` for components.
- **Impact:** Session persists until true refresh expiry + fails; no auto-logout on single 401.

### Improvements
- **Before:** 50s timer → frequent refresh → 401 on expiry → immediate clear/redirect.
- **After:** Reactive primary + smart validate + 5min backup → stable until refresh truly invalid (days).
- **Test:** Login → idle 10+min → no logout despite access expiry (reactive refreshes).

### Next Integration
Call `validateSession()` on protected route entry (App.jsx/Home/Profile useEffect).

## Testing Commands
```bash
cd frontend && npm run dev
# Backend: cd ../backend && python manage.py runserver
# Login, wait, check console/logs → no Unauthorized logout
```

Updated TODO.md next.
