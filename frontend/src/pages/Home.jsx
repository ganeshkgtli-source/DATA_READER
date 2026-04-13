import "../styles/home.css";
import { useNavigate } from "react-router-dom";
import { useEffect, useState } from "react";
import api, { validateSession } from "../api/api";

function Home() {
  const navigate = useNavigate();
  const [user, setUser] = useState(null);

  useEffect(() => {
    const init = async () => {
      if (!localStorage.getItem("access")) {
        navigate("/login");
        return;
      }

      const valid = await validateSession();

      if (valid) {
        fetchUser();
      }
    };

    init();
  }, []);

  const fetchUser = async () => {
    try {
      const res = await api.get("profile/");
      setUser(res.data);

    } catch (err) {
      if (err.response?.status !== 401) {
        handleLogout();
      }
    }
  };

  const handleLogout = async () => {
    try {
      const refresh = localStorage.getItem("refresh");

      if (refresh) {
        await api.post("logout/", { refresh });
      }
    } catch {}

    localStorage.clear();
    navigate("/login");
  };

  return (
    <div className="home-container">

      {/* ---------------- SIDEBAR ---------------- */}
      <div className="sidebar">
        <h2 className="logo">TLIPL</h2>

        <ul className="menu">
          <li onClick={() => navigate("/home")}>Dashboard</li>
          <li>Trades</li>
          <li>Portfolio</li>

          {/* 🔥 PROFILE */}
          <li onClick={() => navigate("/profile")}>Profile</li>

          <li
            onClick={handleLogout}
            style={{ cursor: "pointer", color: "red" }}
          >
            Logout
          </li>
        </ul>
      </div>

      {/* ---------------- MAIN ---------------- */}
      <div className="main">

        {/* NAVBAR */}
        <div className="navbar">
          <h3>
            Welcome, {user ? user.username : "Loading..."} 👋
          </h3>
        </div>

        {/* CONTENT */}
        <div className="content">

          <div className="card">
            <h4>Total Balance</h4>
            <p>₹1,25,000</p>
          </div>

          <div className="card">
            <h4>Today's P&L</h4>
            <p style={{ color: "green" }}>+₹2,350</p>
          </div>

          <div className="card">
            <h4>Open Positions</h4>
            <p>5 Trades</p>
          </div>

        </div>

      </div>
    </div>
  );
}

export default Home;