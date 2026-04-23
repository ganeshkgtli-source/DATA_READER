import { useState } from "react";
import api from "../api/api.js";
import { useNavigate, Link } from "react-router-dom";
// import "../styles/auth.css";

function Login() {
  const navigate = useNavigate();

  const [form, setForm] = useState({
    identifier: "",
    password: ""
  });

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();

    setLoading(true);
    setError("");

    try {
      const res = await api.post("login/", form);

      console.log("Login Response:", res.data);

      // SAVE TOKENS
      localStorage.setItem("access", res.data.tokens.access);
      localStorage.setItem("refresh", res.data.tokens.refresh);
      localStorage.setItem("role", res.data.role);
      localStorage.setItem("refreshFails", "0");

      // =========================
      // USER WITH DHAN LOGIN FLOW
      // =========================
      if (res.data.dhan_login_url) {
        window.location.href = res.data.dhan_login_url;
        return;
      }

      // =========================
      // ROLE-BASED REDIRECTION
      // =========================
      if (res.data.redirect_to) {
        navigate(res.data.redirect_to);
        return;
      }

      // FALLBACK
      navigate("/home");

    } catch (err) {
      const data = err.response?.data;

      if (data?.email_verification_required) {
        navigate("/register", {
          state: {
            email: data.email,
            verifyOnly: true
          }
        });
      } else {
        setError(data?.error || "Invalid credentials");
      }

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

        <h2 className="auth-title">Login</h2>

        {error && <p className="auth-error">{error}</p>}

        <form onSubmit={handleSubmit}>
          <input
            className="auth-input"
            name="identifier"
            placeholder="Email / Phone / Username"
            value={form.identifier}
            onChange={(e) =>
              setForm({
                ...form,
                identifier: e.target.value
              })
            }
            required
          />

          <input
            className="auth-input"
            type="password"
            name="password"
            placeholder="Password"
            value={form.password}
            onChange={(e) =>
              setForm({
                ...form,
                password: e.target.value
              })
            }
            required
          />

          <button className="auth-button" disabled={loading}>
            {loading ? "Logging in..." : "Login"}
          </button>
        </form>

        <div className="auth-footer">
          Don’t have an account?{" "}
          <Link to="/register">Register</Link>
        </div>

      </div>
    </div>
  );
}

export default Login;