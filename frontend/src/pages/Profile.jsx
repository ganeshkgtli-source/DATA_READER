import { useEffect, useState } from "react";
import api, { validateSession } from "../api/api.js";
import Layout from "../components/Layout";
// import "../styles/profile.css";

import { ToastContainer, toast } from "react-toastify";
import "react-toastify/dist/ReactToastify.css";

export default function Profile() {
  const [data, setData] = useState({});
  const [showKeys, setShowKeys] = useState(false);

  const [password, setPassword] = useState("");
  const [apiKey, setApiKey] = useState("");
  const [apiSecret, setApiSecret] = useState("");

  const [oldPassword, setOldPassword] = useState("");
  const [newPassword1, setNewPassword1] = useState("");
  const [confirmPassword1, setConfirmPassword1] = useState("");

  const [otp, setOtp] = useState("");
  const [otpSent, setOtpSent] = useState(false);
  const [newPassword2, setNewPassword2] = useState("");
  const [confirmPassword2, setConfirmPassword2] = useState("");

  useEffect(() => {
    const init = async () => {
      const valid = await validateSession();
      if (valid) fetchProfile();
    };
    init();
  }, []);

  const fetchProfile = async () => {
    try {
      const res = await api.get("profile/");
      setData(res.data);
    } catch (err) {
      console.error("Profile fetch failed:", err);
    }
  };

  const logoutUser = (message) => {
    toast.success(message);
    setTimeout(() => {
      localStorage.clear();
      window.location.href = "/login";
    }, 1500);
  };

  const updateApi = async () => {
    try {
      await api.post("profile/update-credentials/", {
        api_key: apiKey,
        api_secret: apiSecret,
        password,
      });

      toast.success("API updated successfully ✅");

      setApiKey("");
      setApiSecret("");
      setPassword("");
    } catch (err) {
      toast.error(err.response?.data?.error || "Failed ❌");
    }
  };

  const changePasswordOld = async () => {
    if (newPassword1 !== confirmPassword1) {
      toast.error("Passwords do not match ❌");
      return;
    }

    try {
      const res = await api.post("profile/change-password/", {
        old_password: oldPassword,
        new_password: newPassword1,
        confirm_password: confirmPassword1,
      });

      if (res.data.force_logout) {
        logoutUser(res.data.message);
      }
    } catch (err) {
      toast.error(err.response?.data?.error || "Failed ❌");
    }
  };

  const sendOtp = async () => {
    try {
      await api.post("profile/send-otp/");
      setOtpSent(true);
      toast.success("OTP sent to your email 📩");
    } catch (err) {
      toast.error(err.response?.data?.error || "Failed ❌");
    }
  };

  const verifyOtpAndChange = async () => {
    if (newPassword2 !== confirmPassword2) {
      toast.error("Passwords do not match ❌");
      return;
    }

    try {
      const res = await api.post("profile/verify-otp-password/", {
        otp,
        new_password: newPassword2,
        confirm_password: confirmPassword2,
      });

      if (res.data.force_logout) {
        logoutUser(res.data.message);
      }
    } catch (err) {
      toast.error(err.response?.data?.error || "Invalid OTP ❌");
    }
  };

  return (
    <Layout>
      <div className="profile-wrapper">
        <div className="profile-card">
          <h2 className="profile-title">User Profile</h2>

          <div className="profile-grid">
            {/* LEFT */}
            <div className="profile-left">
              <div className="profile-section">
                <h3>Profile</h3>
                <p><b>Username:</b> {data.username}</p>
                <p><b>Email:</b> {data.email}</p>
                <p><b>Phone:</b> {data.phone}</p>
              </div>

              <div className="profile-section">
                <h3>API Credentials</h3>
                <p><b>Client ID:</b> {data.client_id}</p>
                <p><b>API Key:</b> {showKeys ? data.api_key : "********"}</p>
                <p><b>API Secret:</b> {showKeys ? data.api_secret : "********"}</p>

                <button className="profile-toggle-btn" onClick={() => setShowKeys(!showKeys)}>
                  {showKeys ? "Hide Keys 🔒" : "Show Keys 👁️"}
                </button>
              </div>

              <div className="profile-section">
                <h3>Update API</h3>
                <input className="profile-input" placeholder="API Key" onChange={(e) => setApiKey(e.target.value)} />
                <input className="profile-input" placeholder="API Secret" onChange={(e) => setApiSecret(e.target.value)} />
                <input className="profile-input" type="password" placeholder="Password" onChange={(e) => setPassword(e.target.value)} />
                <button className="profile-button" onClick={updateApi}>Update API</button>
              </div>
            </div>

            {/* RIGHT */}
            <div className="profile-right">
              <div className="profile-section">
                <h3>Change Password</h3>
                <input className="profile-input" type="password" placeholder="Old Password" onChange={(e) => setOldPassword(e.target.value)} />
                <input className="profile-input" type="password" placeholder="New Password" onChange={(e) => setNewPassword1(e.target.value)} />
                <input className="profile-input" type="password" placeholder="Confirm Password" onChange={(e) => setConfirmPassword1(e.target.value)} />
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
                    <input className="profile-input" placeholder="Enter OTP" onChange={(e) => setOtp(e.target.value)} />
                    <input className="profile-input" type="password" placeholder="New Password" onChange={(e) => setNewPassword2(e.target.value)} />
                    <input className="profile-input" type="password" placeholder="Confirm Password" onChange={(e) => setConfirmPassword2(e.target.value)} />
                    <button className="profile-button" onClick={verifyOtpAndChange}>
                      Verify & Change Password
                    </button>
                  </>
                )}
              </div>
            </div>
          </div>
        </div>

        <ToastContainer position="top-right" autoClose={3000} theme="colored" />
      </div>
    </Layout>
  );
}