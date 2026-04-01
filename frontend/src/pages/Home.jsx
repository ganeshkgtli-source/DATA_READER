import "../styles/home.css";
import { useNavigate } from "react-router-dom";
import { useEffect, useState } from "react";
import axios from "axios";

function Home() {
  const navigate = useNavigate();

  const [user, setUser] = useState(null);
  const token = localStorage.getItem("access");

  // ---------------- FETCH USER ----------------
  useEffect(() => {
    if (!token) return navigate("/login");
    fetchUser();
  }, []);

  const fetchUser = async () => {
    try {
      const res = await axios.get(
        "http://127.0.0.1:8000/api/profile/",
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      // ✅ FIXED (no .user)
      setUser(res.data);

    } catch (err) {
      console.error("User fetch error:", err);
      handleLogout();
    }
  };

  // ---------------- LOGOUT ----------------
  const handleLogout = async () => {
    try {
      const refresh = localStorage.getItem("refresh");

      if (refresh) {
        await axios.post(
          "http://127.0.0.1:8000/api/logout/",
          { refresh },
          {
            headers: {
              Authorization: `Bearer ${token}`,
            },
          }
        );
      }
    } catch (err) {
      console.log("Logout error:", err);
    }

    localStorage.removeItem("access");
    localStorage.removeItem("refresh");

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