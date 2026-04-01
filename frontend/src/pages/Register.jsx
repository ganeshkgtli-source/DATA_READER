import { useState, useEffect } from "react";
import axios from "axios";
import { useNavigate, Link, useLocation } from "react-router-dom";
import "../styles/auth.css";

function Register() {

  const navigate = useNavigate();
  const location = useLocation();

  const verifyOnly = location.state?.verifyOnly || false;
  const prefilledEmail = location.state?.email || "";

  const [form, setForm] = useState({
    username: "",
    email: prefilledEmail,
    phone: "",
    password: "",
    client_id: "",
    api_key: "",
    api_secret: "",
    terms: false
  });

  const [otp, setOtp] = useState("");
  const [showOtp, setShowOtp] = useState(false);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  // 🔥 Auto open OTP if coming from login
  useEffect(() => {
    if (verifyOnly) {
      setShowOtp(true);
      setSuccess("Enter OTP sent to your email 📩");
    }
  }, [verifyOnly]);

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;

    setForm({
      ...form,
      [name]: type === "checkbox" ? checked : value
    });
  };

  // ================= REGISTER =================
  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!form.terms) {
      setError("Please accept Terms & Conditions");
      return;
    }

    try {
      setLoading(true);

      const res = await axios.post(
        "http://127.0.0.1:8000/api/register/",
        {
          ...form,
          terms_accepted: form.terms
        }
      );

      if (res.data.status === "success" || res.data.status === "pending") {
        setShowOtp(true);
        setSuccess(res.data.message);
        setError("");
      }

    } catch (err) {
      setError(err.response?.data?.message || "Registration failed");
    } finally {
      setLoading(false);
    }
  };

  // ================= VERIFY OTP =================
  const handleVerifyOtp = async () => {
    try {
      setLoading(true);

      const res = await axios.post(
        "http://127.0.0.1:8000/api/verify-email/",
        {
          email: form.email,
          otp: otp
        }
      );

      setSuccess("Email verified successfully ✅");
      setError("");

      // 🔥 SAVE TOKENS
      if (res.data.tokens) {
        localStorage.setItem("access", res.data.tokens.access);
        localStorage.setItem("refresh", res.data.tokens.refresh);
      }

      setTimeout(() => {
        navigate("/home");
      }, 1500);

    } catch (err) {
      setError(err.response?.data?.message || "Invalid OTP");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-wrapper">
      <div className="auth-card">

        <div className="logo">
          <span className="logo-red">T</span>ime&nbsp;
          <span className="logo-red">L</span>ine&nbsp;
          <span className="logo-red">I</span>nvestments&nbsp;
          <span className="logo-red">P</span>vt&nbsp;
          <span className="logo-red">L</span>td
        </div>

        <h2 className="auth-title">Create Account</h2>

        {error && <p className="auth-error">{error}</p>}
        {success && <p className="auth-success">{success}</p>}

        <form onSubmit={handleSubmit}>

          {/* 🔥 Hide form if verifyOnly */}
          {!verifyOnly && (
            <>
              <input className="auth-input" name="username" placeholder="Username" onChange={handleChange} required />

              <div className="email-row">
                <input
                  className="auth-input"
                  type="email"
                  name="email"
                  placeholder="Email"
                  onChange={handleChange}
                  value={form.email}
                  required
                  disabled={showOtp}
                />
              </div>

              <input className="auth-input" name="phone" placeholder="Phone" onChange={handleChange} required />
              <input className="auth-input" type="password" name="password" placeholder="Password" onChange={handleChange} required />
              <input className="auth-input" name="client_id" placeholder="Dhan Client ID" onChange={handleChange} required />
              <input className="auth-input" name="api_key" placeholder="API Key" onChange={handleChange} required />
              <input className="auth-input" name="api_secret" placeholder="API Secret" onChange={handleChange} required />

              <label className="auth-terms">
                <input type="checkbox" name="terms" onChange={handleChange} />
                Accept Terms & Conditions
              </label>

              <button className="auth-button" disabled={loading}>
                {loading ? "Processing..." : "Register"}
              </button>
            </>
          )}

          {/* OTP SECTION */}
          {showOtp && (
            <div className="otp-row">
              <input
                className="auth-input"
                placeholder="Enter OTP"
                value={otp}
                onChange={(e) => setOtp(e.target.value)}
              />

              <button
                type="button"
                className="verify-btn"
                onClick={handleVerifyOtp}
                disabled={loading}
              >
                {loading ? "Verifying..." : "Submit"}
              </button>
            </div>
          )}

        </form>

        <div className="auth-footer">
          Already have an account? <Link to="/login">Login</Link>
        </div>

      </div>
    </div>
  );
}

export default Register;