import { useEffect, useState } from "react";
import axios from "axios";
import "../styles/profile.css";

import { ToastContainer, toast } from "react-toastify";
import "react-toastify/dist/ReactToastify.css";

/* ================= SAFE INTERCEPTOR ================= */
axios.interceptors.response.use(
  res => res,
  err => {
    const status = err.response?.status;
    const message = err.response?.data?.detail || err.response?.data?.error;

    // ✅ ONLY logout if token truly invalid
    if (
      status === 401 &&
      message === "Given token not valid for any token type"
    ) {
      localStorage.clear();
      window.location.href = "/login";
    }

    return Promise.reject(err);
  }
);

function Profile() {
  const [data, setData] = useState({});
  const [showKeys, setShowKeys] = useState(false);

  const [password, setPassword] = useState("");
  const [apiKey, setApiKey] = useState("");
  const [apiSecret, setApiSecret] = useState("");

  // 🔐 OLD PASSWORD METHOD
  const [oldPassword, setOldPassword] = useState("");
  const [newPassword1, setNewPassword1] = useState("");
  const [confirmPassword1, setConfirmPassword1] = useState("");

  // 🔐 OTP METHOD
  const [otp, setOtp] = useState("");
  const [otpSent, setOtpSent] = useState(false);
  const [newPassword2, setNewPassword2] = useState("");
  const [confirmPassword2, setConfirmPassword2] = useState("");

  const getToken = () => localStorage.getItem("access");

  useEffect(() => {
    fetchProfile();
  }, []);

  /* ================= FETCH PROFILE ================= */
  const fetchProfile = async () => {
    try {
      const res = await axios.get(
        "http://127.0.0.1:8000/api/profile/",
        {
          headers: { Authorization: `Bearer ${getToken()}` }
        }
      );
      setData(res.data);

    } catch (err) {
      const status = err.response?.status;

      // ✅ Only redirect if truly unauthorized
      if (status === 401) {
        console.log("Token expired → redirect login");
        localStorage.clear();
        window.location.href = "/login";
      }
    }
  };

  /* ================= LOGOUT ================= */
  const logoutUser = (message) => {
    toast.success(message);

    setTimeout(() => {
      localStorage.clear();
      window.location.href = "/login";
    }, 1500);
  };

  /* ================= TOGGLE KEYS ================= */
  const toggleKeys = () => {
    setShowKeys(!showKeys);
  };

  /* ================= UPDATE API ================= */
  const updateApi = async () => {
    try {
      await axios.post(
        "http://127.0.0.1:8000/api/profile/update-credentials/",
        {
          api_key: apiKey,
          api_secret: apiSecret,
          password
        },
        { headers: { Authorization: `Bearer ${getToken()}` } }
      );

      toast.success("API updated successfully ✅");

      setApiKey("");
      setApiSecret("");
      setPassword("");

    } catch (err) {
      toast.error(err.response?.data?.error || "Failed ❌");
    }
  };

  /* ================= OLD PASSWORD ================= */
  const changePasswordOld = async () => {
    if (newPassword1 !== confirmPassword1) {
      toast.error("Passwords do not match ❌");
      return;
    }

    try {
      const res = await axios.post(
        "http://127.0.0.1:8000/api/profile/change-password/",
        {
          old_password: oldPassword,
          new_password: newPassword1,
          confirm_password: confirmPassword1
        },
        { headers: { Authorization: `Bearer ${getToken()}` } }
      );

      if (res.data.force_logout) {
        logoutUser(res.data.message);
      }

    } catch (err) {
      toast.error(err.response?.data?.error || "Failed ❌");
    }
  };

  /* ================= SEND OTP ================= */
  const sendOtp = async () => {
    try {
      await axios.post(
        "http://127.0.0.1:8000/api/profile/send-otp/",
        {},
        { headers: { Authorization: `Bearer ${getToken()}` } }
      );

      setOtpSent(true);
      toast.success("OTP sent to your email 📩");

    } catch (err) {
      toast.error(err.response?.data?.error || "Failed ❌");
    }
  };

  /* ================= OTP CHANGE ================= */
  const verifyOtpAndChange = async () => {
    if (newPassword2 !== confirmPassword2) {
      toast.error("Passwords do not match ❌");
      return;
    }

    try {
      const res = await axios.post(
        "http://127.0.0.1:8000/api/profile/verify-otp-password/",
        {
          otp,
          new_password: newPassword2,
          confirm_password: confirmPassword2
        },
        { headers: { Authorization: `Bearer ${getToken()}` } }
      );

      if (res.data.force_logout) {
        logoutUser(res.data.message);
      }

    } catch (err) {
      // ✅ NO LOGOUT HERE
      toast.error(err.response?.data?.error || "Invalid OTP ❌");
    }
  };

  return (
    <div className="profile-wrapper">
      <div className="profile-card">
  
        <h2 className="profile-title">User Profile</h2>

        <div className="profile-grid">

          {/* LEFT SIDE */}
     <div className="left">

            <div className="profile-section">
              <h3>Profile</h3>
              <p className="profile-text"><b>Username:</b> {data.username}</p>
              <p className="profile-text"><b>Email:</b> {data.email}</p>
              <p className="profile-text"><b>Phone:</b> {data.phone}</p>
            </div>

            <div className="profile-section">
              <h3>API Credentials</h3>
              <p className="profile-text"><b>Client ID:</b> {data.client_id}</p>
              <p className="profile-text"><b>API Key:</b> {showKeys ? data.api_key : "********"}</p>
              <p className="profile-text"><b>API Secret:</b> {showKeys ? data.api_secret : "********"}</p>

              <button className="profile-toggle-btn" onClick={toggleKeys}>
                {showKeys ? "Hide Keys 🔒" : "Show Keys 👁️"}
              </button>
            </div>

            <div className="profile-section">
              <h3>Update API</h3>
              <input className="profile-input" placeholder="API Key" onChange={e => setApiKey(e.target.value)} />
              <input className="profile-input" placeholder="API Secret" onChange={e => setApiSecret(e.target.value)} />
              <input className="profile-input" type="password" placeholder="Password" onChange={e => setPassword(e.target.value)} />
              <button className="profile-button" onClick={updateApi}>Update API</button>
            </div>

          </div>

          {/* RIGHT SIDE */}
         
 <div className="right">
            <div className="profile-section">
              <h3>Change Password</h3>
              <input className="profile-input" type="password" placeholder="Old Password" onChange={e => setOldPassword(e.target.value)} />
              <input className="profile-input" type="password" placeholder="New Password" onChange={e => setNewPassword1(e.target.value)} />
              <input className="profile-input" type="password" placeholder="Confirm Password" onChange={e => setConfirmPassword1(e.target.value)} />
              <button className="profile-button" onClick={changePasswordOld}>Change Password</button>
            </div>

            <div className="profile-divider"></div>

            <div className="profile-section">
              <h3>Change via OTP</h3>

              {!otpSent ? (
                <button className="profile-button" onClick={sendOtp}>
                  Send OTP
                </button>
              ) : (
                <>
                  <input className="profile-input" placeholder="Enter OTP" onChange={e => setOtp(e.target.value)} />
                  <input className="profile-input" type="password" placeholder="New Password" onChange={e => setNewPassword2(e.target.value)} />
                  <input className="profile-input" type="password" placeholder="Confirm Password" onChange={e => setConfirmPassword2(e.target.value)} />
                  <button className="profile-button" onClick={verifyOtpAndChange}>
                    Verify & Change Password
                  </button>
                </>
              )}

            </div>
</div>
          </div>

        </div>

        {/* TOASTER */}
        <ToastContainer position="top-right" autoClose={3000} theme="colored" />

      </div>
    
  );
}

export default Profile;