import "../../styles/admin.css";

export default function AdminDashboard() {
  return (
    <div className="admin-dashboard">

      {/* HERO SECTION */}
      <div className="dashboard-hero">
        <div>
          <h1>Welcome Back, Admin 👋</h1>
          <p>
            Manage clients, configure live trading strategies,
            and control your platform settings from one place.
          </p>
        </div>
      </div>

      {/* STATS */}
      <div className="stats-grid">

        <div className="stat-card">
          <h2>24</h2>
          <p>Total Clients</p>
        </div>

        <div className="stat-card">
          <h2>8</h2>
          <p>Active Strategies</p>
        </div>

        <div className="stat-card">
          <h2>5</h2>
          <p>Running Trades</p>
        </div>

        <div className="stat-card">
          <h2>₹1.24L</h2>
          <p>Total P&L</p>
        </div>

      </div>

      {/* FEATURE EXPLANATION */}
      <div className="feature-grid">

        <div className="feature-card">
          <h3>👥 Client Details</h3>
          <p>
            View and manage all assigned trading clients,
            monitor status, and inspect client accounts.
          </p>
        </div>

        <div className="feature-card">
          <h3>📈 Strategy Settings</h3>
          <p>
            Create and configure unlimited live trading strategies
            with dynamic entry/exit conditions.
          </p>
        </div>

        <div className="feature-card">
          <h3>⚙️ Account Settings</h3>
          <p>
            Manage your admin profile, change password,
            and configure security settings.
          </p>
        </div>

      </div>

    </div>
  );
}