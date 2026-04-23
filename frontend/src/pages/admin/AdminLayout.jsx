import { Outlet, Link, useNavigate } from "react-router-dom";
import "../../styles/admin.css";

export default function AdminLayout() {
  const navigate = useNavigate();

  const logout = () => {
    localStorage.clear();
    navigate("/login");
  };

  return (
    <div className="admin-layout">
      <aside className="admin-sidebar">
      

        <Link to="/admin/dashboard">Dashboard</Link>
        <Link to="/admin/client-details">Client Details</Link>
        <Link to="/admin/strategy">Create Strategy</Link>
        <Link to="/admin/my-strategies">My Strategies</Link>
        <Link to="/admin/all-strategies">All Strategies</Link>
        <Link to="/admin/account">Account Settings</Link>

        <button onClick={logout}>Logout</button>
      </aside>

      <main className="admin-content">
        <Outlet />
      </main>
    </div>
  );
}