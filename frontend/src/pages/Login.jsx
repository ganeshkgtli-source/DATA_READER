import { useState } from "react";
import axios from "axios";
import { useNavigate, Link } from "react-router-dom";
import "../styles/auth.css";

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
      const res = await axios.post(
        "http://127.0.0.1:8000/api/login/",
        form
      );

      // ✅ SAVE TOKENS
      localStorage.setItem("access", res.data.tokens.access);
      localStorage.setItem("refresh", res.data.tokens.refresh);

      // 🔥 HANDLE DHAN LOGIN
      if (res.data.dhan_login_url) {
        window.location.href = res.data.dhan_login_url;
      } else {
        navigate("/home");
      }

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

        <h2 className="auth-title">Login</h2>

        {error && <p className="auth-error">{error}</p>}

        <form onSubmit={handleSubmit}>
          <input
            className="auth-input"
            name="identifier"
            placeholder="Email / Phone / Username"
            onChange={(e) =>
              setForm({ ...form, identifier: e.target.value })
            }
            required
          />

          <input
            className="auth-input"
            type="password"
            name="password"
            placeholder="Password"
            onChange={(e) =>
              setForm({ ...form, password: e.target.value })
            }
            required
          />

          <button className="auth-button" disabled={loading}>
            {loading ? "Logging in..." : "Login"}
          </button>
        </form>

        <div className="auth-footer">
          Don’t have an account? <Link to="/register">Register</Link>
        </div>

      </div>
    </div>
  );
}

export default Login;