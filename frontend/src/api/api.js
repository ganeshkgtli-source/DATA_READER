import axios from "axios";

/* ================= API INSTANCE ================= */
const api = axios.create({
  baseURL: "http://127.0.0.1:8000/api/",
});

/* ================= AUTH HEADER ================= */
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access");

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  return config;
});

/* ================= REFRESH CONTROL ================= */
let refreshTimer = null;
let isRefreshing = false;

/* ================= LOGOUT ================= */
export const logout = () => {
  stopRefreshTimer();

  localStorage.removeItem("access");
  localStorage.removeItem("refresh");

  window.location.href = "/login";
};

/* ================= REFRESH TOKEN ================= */
export const refreshAccessToken = async () => {
  if (isRefreshing) return true;

  isRefreshing = true;

  try {
    const refresh = localStorage.getItem("refresh");

    if (!refresh) throw new Error("No refresh token");

    const res = await axios.post(
      "http://127.0.0.1:8000/api/token/refresh/",
      { refresh }
    );

    localStorage.setItem("access", res.data.access);

    if (res.data.refresh) {
      localStorage.setItem("refresh", res.data.refresh);
    }

    console.log("✅ Access token refreshed");

    return true;

  } catch (err) {
    console.log("❌ Refresh failed");
    logout();
    return false;

  } finally {
    isRefreshing = false;
  }
};

/* ================= PROACTIVE REFRESH TIMER ================= */
export const startRefreshTimer = () => {
  stopRefreshTimer();

  refreshTimer = setInterval(async () => {
    await refreshAccessToken();
  }, 50 * 1000); // Refresh every 50 sec

  console.log("⏱️ Auto refresh started");
};

export const stopRefreshTimer = () => {
  if (refreshTimer) {
    clearInterval(refreshTimer);
    refreshTimer = null;
  }
};

/* ================= SESSION VALIDATION ================= */
export const validateSession = async () => {
  const refresh = localStorage.getItem("refresh");

  if (!refresh) {
    logout();
    return false;
  }

  startRefreshTimer();

  return true;
};

/* ================= FALLBACK INTERCEPTOR ================= */
api.interceptors.response.use(
  (response) => response,

  async (error) => {
    const originalRequest = error.config;

    if (
      error.response?.status === 401 &&
      !originalRequest._retry
    ) {
      originalRequest._retry = true;

      const success = await refreshAccessToken();

      if (success) {
        originalRequest.headers.Authorization =
          `Bearer ${localStorage.getItem("access")}`;

        return api(originalRequest);
      }
    }

    return Promise.reject(error);
  }
);

export default api;