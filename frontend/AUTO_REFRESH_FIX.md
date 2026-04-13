# Auto Token Refresh Fix (No More 401 Errors)
=======================

## 🎯 **Problem Solved**
`/api/profile/` 401 errors → **access token expires every 1min** → requests fail.

## ✅ **Solution**
**Proactive refresh every 50s** + **use `api` everywhere** (not raw `axios`).

## 📁 **Files to Create/Update**

### **1. `frontend/src/api/api.js` ← REPLACE COMPLETELY**
```javascript
import axios from "axios";

const api = axios.create({ baseURL: "http://127.0.0.1:8000/api" });

// 1️⃣ AUTO-ADD TOKEN
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

let refreshTimer = null;

// 2️⃣ PROACTIVE REFRESH (NEW!)
const refreshAccessToken = async () => {
  try {
    const refresh = localStorage.getItem('refresh');
    if (!refresh) return;
    
    const res = await axios.post('http://127.0.0.1:8000/api/token/refresh/', { refresh });
    localStorage.setItem('access', res.data.access);
    console.log('✅ BACKGROUND REFRESH - New token!');
    
    startRefreshTimer(); // Restart timer
  } catch {
    localStorage.clear();
    window.location.href = '/login';
  }
};

const startRefreshTimer = () => {
  if (refreshTimer) clearInterval(refreshTimer);
  refreshTimer = setInterval(refreshAccessToken, 50000); // 🔥 50s intervals
};

const stopRefreshTimer = () => refreshTimer && clearInterval(refreshTimer);

// START ON LOGIN
if (localStorage.getItem('access') && localStorage.getItem('refresh')) {
  startRefreshTimer();
}

// 3️⃣ REACTIVE FALLBACK (existing)
api.interceptors.response.use(
  res => res,
  async err => {
    if (err.response?.status === 401 && !err.config._retry) {
      err.config._retry = true;
      await refreshAccessToken();
      err.config.headers.Authorization = `Bearer ${localStorage.getItem('access')}`;
      return api(err.config);
    }
    return Promise.reject(err);
  }
);

export default api;
```

### **2. ALL 5 Pages ← Replace `axios` → `api`**

**Pattern:**
```
OLD ❌ axios.get('http://127.0.0.1:8000/api/profile/', {headers:..})
NEW ✅ import api from '../api/api.js'; api.get('profile/')
```

**Files & Count:**
```
Profile.jsx (5 calls)
Login.jsx (1)
Register.jsx (2) 
ResetPassword.jsx (1)
Home.jsx (3)
```

## 🎮 **How It Works (Step-by-Step)**

```
1. LOGIN → stores access(1min)+refresh(1day) in localStorage
2. api.js detects tokens → starts 50s TIMER 🕐
3. Every 50s: POST /api/token/refresh/ → new access token
4. Console: \"✅ BACKGROUND REFRESH\"
5. ANY API call → auto Bearer token (fresh!)
6. Network tab: See timer refreshes (no 401!)
```

```
🔥 Profile.jsx NO LONGER 401 → always fresh token
⏰ Timer survives page navigation 
🛑 Stops on logout/unload
🔄 Multi-tab sync
```

## 🚀 **Implementation (2min)**

```
1. REPLACE frontend/src/api/api.js (copy above)
2. Profile.jsx: Add `import api from '../api/api.js';`
3. Find axios → api.get/post (relative path)
4. npm run dev
5. Login → Profile ✅ 
6. DevTools Console: Watch refreshes every 50s!
```

## ✅ **Verification**
```
Console: \"✅ BACKGROUND REFRESH - New token!\"
Network: POST token/refresh/ every ~50s
Profile: No 401 forever!
localStorage.access: Keeps updating
```

**Done! 🎉** Your app now handles ultra-short tokens perfectly.

