import { useState, useEffect } from "react";
import api from "../api/api.js";
import { useNavigate, Link, useLocation } from "react-router";
import { useTheme } from "../context/ThemeContext";
import { Sun, Moon } from "lucide-react";
import "../styles/auth.css";

export default function Register() {
  const navigate = useNavigate();
  const location = useLocation();
  const { theme, toggleTheme } = useTheme();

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
    terms: false,
  });

  const [otp, setOtp] = useState("");
  const [showOtp, setShowOtp] = useState(false);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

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
      [name]: type === "checkbox" ? checked : value,
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!form.terms) {
      setError("Please accept Terms & Conditions");
      return;
    }

    try {
      setLoading(true);

      const res = await api.post("register/", {
        ...form,
        terms_accepted: form.terms,
      });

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

  const handleVerifyOtp = async () => {
    try {
      setLoading(true);

      const res = await api.post("verify-email/", {
        email: form.email,
        otp,
      });

      if (res.data.tokens) {
        localStorage.setItem("access", res.data.tokens.access);
        localStorage.setItem("refresh", res.data.tokens.refresh);
      }

      setSuccess("Email verified successfully ✅");

      setTimeout(() => navigate("/home"), 1500);
    } catch (err) {
      setError(err.response?.data?.message || "Invalid OTP");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-wrapper">
      <button className="auth-theme-toggle" onClick={toggleTheme}>
        {theme === "light" ? <Moon size={18} /> : <Sun size={18} />}
      </button>

      <div className="auth-card">
        <div className="logo">
          <span className="logo-red">T</span>ime{" "}
          <span className="logo-red">L</span>ine{" "}
          <span className="logo-red">I</span>nvestments{" "}
          <span className="logo-red">P</span>vt{" "}
          <span className="logo-red">L</span>td
        </div>

        <h2 className="auth-title">Create Account</h2>

        {error && <p className="auth-error">{error}</p>}
        {success && <p className="auth-success">{success}</p>}

        <form onSubmit={handleSubmit}>
          {!verifyOnly && (
            <>
              <input className="auth-input" name="username" placeholder="Username" onChange={handleChange} required />
              <input className="auth-input" type="email" name="email" placeholder="Email" value={form.email} onChange={handleChange} required disabled={showOtp} />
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