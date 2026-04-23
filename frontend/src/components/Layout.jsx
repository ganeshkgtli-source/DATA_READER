import { useState } from "react";
import { useNavigate, useLocation } from "react-router-dom";
import {
  Menu,
  X,
  User,
  LogOut,
  LayoutDashboard,
  TrendingUp,
  Briefcase,
  Sun,
  Moon,
} from "lucide-react";
import { useTheme } from "../context/ThemeContext";
import "../styles/layout.css";

export default function Layout({ children, user }) {
  const navigate = useNavigate();
  const location = useLocation();
  const { theme, toggleTheme } = useTheme();

  const [sidebarOpen, setSidebarOpen] = useState(false);

  const navItems = [
    { label: "Dashboard", path: "/home", icon: <LayoutDashboard size={18} /> },
    { label: "Trades", path: "/trades", icon: <TrendingUp size={18} /> },
    { label: "Portfolio", path: "/portfolio", icon: <Briefcase size={18} /> },
  ];

  const logout = () => {
    localStorage.clear();
    navigate("/login");
  };

  return (
    <div className="layout-container">
      {/* MOBILE OVERLAY */}
      {sidebarOpen && (
        <div
          className="sidebar-overlay"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* SIDEBAR */}
      <aside className={`sidebar ${sidebarOpen ? "open" : ""}`}>
        <div>
          <div className="sidebar-header">
            <h2 className="sidebar-logo">TLI</h2>

            <button
              className="close-sidebar"
              onClick={() => setSidebarOpen(false)}
            >
              <X size={20} />
            </button>
          </div>

          <nav className="sidebar-nav">
            {navItems.map((item) => (
              <button
                key={item.path}
                className={`nav-item ${
                  location.pathname === item.path ? "active" : ""
                }`}
                onClick={() => {
                  navigate(item.path);
                  setSidebarOpen(false);
                }}
              >
                {item.icon}
                <span>{item.label}</span>
              </button>
            ))}
          </nav>
        </div>

        <div className="sidebar-bottom">
          <button className="nav-item" onClick={toggleTheme}>
            {theme === "dark" ? <Sun size={18} /> : <Moon size={18} />}
            <span>{theme === "dark" ? "Light Mode" : "Dark Mode"}</span>
          </button>

          <button className="nav-item logout" onClick={logout}>
            <LogOut size={18} />
            <span>Logout</span>
          </button>
        </div>
      </aside>

      {/* MAIN CONTENT */}
      <div className="main-content">
        <header className="navbar">
          <div className="navbar-left">
            <button
              className="menu-btn"
              onClick={() => setSidebarOpen(true)}
            >
              <Menu size={22} />
            </button>

            <h2>Welcome back, {user?.username || "User"}</h2>
          </div>

          <div className="navbar-logo">
            <span className="logo-red">T</span>ime Line Investments Pvt Ltd
          </div>

          <div
            className="profile-chip"
            onClick={() => navigate("/profile")}
          >
            <User size={18} />
          </div>
        </header>

        <main className="page-content">{children}</main>

        <footer className="layout-footer">
          © {new Date().getFullYear()} Time Line Investments Pvt Ltd
        </footer>
      </div>
    </div>
  );
}