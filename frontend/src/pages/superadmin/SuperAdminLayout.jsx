import { Link, Outlet, useNavigate } from "react-router-dom";
import { logout } from "../../api/api";
import "../../styles/superadmin.css";

function SuperAdminLayout() {
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <div className="superadmin-container">

      <aside className="superadmin-sidebar">

        <div className="sidebar-logo">
          <span className="logo-red">T</span>
          <span className="logo-red">L</span>
          <span className="logo-red">I</span>
        </div>

        <h2>Super Admin</h2>

        <Link to="/super-admin/dashboard">Dashboard</Link>
        <Link to="/super-admin/users">Users / Clients</Link>
        <Link to="/super-admin/admins">Admins List</Link>
        <Link to="/super-admin/create-admin">Create Admin</Link>

        <button className="logout-btn" onClick={handleLogout}>
          Logout
        </button>

      </aside>

      <main className="superadmin-content">
        <Outlet />
      </main>

    </div>
  );
}

export default SuperAdminLayout;