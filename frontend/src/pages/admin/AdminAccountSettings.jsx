import { useEffect, useState } from "react";
import api from "../../api/api";
import "../../styles/admin.css";

import { ToastContainer, toast } from "react-toastify";
import "react-toastify/dist/ReactToastify.css";

export default function AdminAccountSettings() {
  const [profile, setProfile] = useState({});

  const [oldPassword, setOldPassword] = useState("");
  const [newPassword1, setNewPassword1] = useState("");
  const [confirmPassword1, setConfirmPassword1] = useState("");

  const [otpSent, setOtpSent] = useState(false);
  const [otp, setOtp] = useState("");
  const [newPassword2, setNewPassword2] = useState("");
  const [confirmPassword2, setConfirmPassword2] = useState("");

  useEffect(() => {
    fetchProfile();
  }, []);

  const fetchProfile = async () => {
    try {
      const res = await api.get("profile/");
      setProfile(res.data);
    } catch {
      toast.error("Failed to load profile");
    }
  };

  const changePasswordOld = async () => {
    if (newPassword1 !== confirmPassword1) {
      toast.error("Passwords do not match");
      return;
    }

    try {
      await api.post("profile/change-password/", {
        old_password: oldPassword,
        new_password: newPassword1,
        confirm_password: confirmPassword1,
      });

      toast.success("Password changed successfully");
    } catch {
      toast.error("Failed to change password");
    }
  };

  const sendOtp = async () => {
    try {
      await api.post("profile/send-otp/");
      setOtpSent(true);
      toast.success("OTP Sent");
    } catch {
      toast.error("Failed to send OTP");
    }
  };

  const verifyOtpAndChange = async () => {
    if (newPassword2 !== confirmPassword2) {
      toast.error("Passwords do not match");
      return;
    }

    try {
      await api.post("profile/verify-otp-password/", {
        otp,
        new_password: newPassword2,
        confirm_password: confirmPassword2,
      });

      toast.success("Password changed successfully");
    } catch {
      toast.error("Invalid OTP");
    }
  };

  return (
    <div className="admin-account-page">

      <div className="admin-account-header">
        <h1>Account Settings</h1>
        <p>Manage your admin profile and security preferences</p>
      </div>

      <div className="admin-account-grid">

        <div className="admin-profile-card">
          <h3>Admin Profile</h3>

          <div className="profile-info-item">
            <span>Username</span>
            <strong>{profile.username}</strong>
          </div>

          <div className="profile-info-item">
            <span>Email</span>
            <strong>{profile.email}</strong>
          </div>

          <div className="profile-info-item">
            <span>Phone</span>
            <strong>{profile.phone}</strong>
          </div>
        </div>

        <div className="admin-security-card">

          <div className="password-section">
            <h3>Change Password</h3>

            <input
              className="admin-input"
              type="password"
              placeholder="Old Password"
              onChange={(e) => setOldPassword(e.target.value)}
            />

            <input
              className="admin-input"
              type="password"
              placeholder="New Password"
              onChange={(e) => setNewPassword1(e.target.value)}
            />

            <input
              className="admin-input"
              type="password"
              placeholder="Confirm Password"
              onChange={(e) => setConfirmPassword1(e.target.value)}
            />

            <button className="admin-button" onClick={changePasswordOld}>
              Change Password
            </button>
          </div>

          <div className="otp-section">
            <h3>Password Reset via OTP</h3>

            {!otpSent ? (
              <button className="admin-button secondary" onClick={sendOtp}>
                Send OTP
              </button>
            ) : (
              <>
                <input
                  className="admin-input"
                  placeholder="Enter OTP"
                  onChange={(e) => setOtp(e.target.value)}
                />

                <input
                  className="admin-input"
                  type="password"
                  placeholder="New Password"
                  onChange={(e) => setNewPassword2(e.target.value)}
                />

                <input
                  className="admin-input"
                  type="password"
                  placeholder="Confirm Password"
                  onChange={(e) => setConfirmPassword2(e.target.value)}
                />

                <button
                  className="admin-button secondary"
                  onClick={verifyOtpAndChange}
                >
                  Verify & Change Password
                </button>
              </>
            )}
          </div>

        </div>

      </div>

      <ToastContainer position="top-right" autoClose={3000} />
    </div>
  );
}     