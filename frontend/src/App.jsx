import { BrowserRouter as Router, Routes, Route, Navigate } from "react-router-dom";
import "./App.css";

import Register from "./pages/Register";
import Login from "./pages/Login";
import Home from "./pages/Home";
import ResetPassword from "./pages/ResetPassword";
import Profile from "./pages/Profile";
import SuperAdminLayout from "./pages/superadmin/SuperAdminLayout";
import SuperAdminDashboard from "./pages/superadmin/SuperAdminDashboard";
import UsersList from "./pages/superadmin/UsersList";
import UserDetail from "./pages/superadmin/UserDetail";
import AdminsList from "./pages/superadmin/AdminsList";
import CreateAdmin from "./pages/superadmin/CreateAdmin";
// 🔐 Protect routes
const PrivateRoute = ({ children }) => {
  const token = localStorage.getItem("access");
  return token ? children : <Navigate to="/login" />;
};

function App() {
  return (
    <Router>
      <Routes>

        {/* Default */}
        <Route path="/" element={<Navigate to="/login" />} />

        {/* Public */}
        <Route path="/register" element={<Register />} />
        <Route path="/login" element={<Login />} />
        <Route path="/reset-password/:uid/:token" element={<ResetPassword />} />

        {/* Protected */}
        <Route
          path="/home"
          element={
            <PrivateRoute>
              <Home />
            </PrivateRoute>
          }
        />

        <Route
          path="/profile"
          element={
            <PrivateRoute>
              <Profile />
            </PrivateRoute>
          }
        />
<Route path="/super-admin" element={<SuperAdminLayout />}>
  <Route path="dashboard" element={<SuperAdminDashboard />} />
  <Route path="users" element={<UsersList />} />
  <Route path="users/:id" element={<UserDetail />} />
  <Route path="admins" element={<AdminsList />} />
  <Route path="create-admin" element={<CreateAdmin />} />
</Route>
      </Routes>
    </Router>
  );
}

export default App;