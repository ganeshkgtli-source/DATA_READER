import { BrowserRouter as Router, Routes, Route, Navigate } from "react-router-dom";
import "./styles/theme.css";

import Register from "./pages/Register";
import Login from "./pages/Login";
import Home from "./pages/Home";
import ResetPassword from "./pages/ResetPassword";
import Profile from "./pages/Profile";

import { ToastContainer } from "react-toastify";
import "react-toastify/dist/ReactToastify.css";

/* SUPER ADMIN */
import SuperAdminLayout from "./pages/superadmin/SuperAdminLayout";
import SuperAdminDashboard from "./pages/superadmin/SuperAdminDashboard";
import UsersList from "./pages/superadmin/UsersList";
import UserDetail from "./pages/superadmin/UserDetail";
import AdminsList from "./pages/superadmin/AdminsList";
import CreateAdmin from "./pages/superadmin/CreateAdmin";

/* ADMIN */
import AdminLayout from "./pages/admin/AdminLayout";
import AdminDashboard from "./pages/admin/AdminDashboard";
import AdminClientDetails from "./pages/admin/AdminClientDetails";
import AdminStrategyPage from "./pages/admin/AdminStrategyPage";
import AdminMyStrategies from "./pages/admin/AdminMyStrategies";
import AdminAllStrategies from "./pages/admin/AdminAllStrategies";
import AdminStrategyDetail from "./pages/admin/AdminStrategyDetail";
import AdminAccountSettings from "./pages/admin/AdminAccountSettings";


const PrivateRoute = ({ children }) => {
  const token = localStorage.getItem("access");

  return token
    ? children
    : <Navigate to="/login" />;
};


function App() {
  return (
    <Router>

      <Routes>

        {/* DEFAULT */}
        <Route
          path="/"
          element={<Navigate to="/login" />}
        />

        {/* PUBLIC */}
        <Route
          path="/register"
          element={<Register />}
        />

        <Route
          path="/login"
          element={<Login />}
        />

        <Route
          path="/reset-password/:uid/:token"
          element={<ResetPassword />}
        />

        {/* USER */}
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

        {/* SUPER ADMIN */}
        <Route
          path="/super-admin"
          element={
            <PrivateRoute>
              <SuperAdminLayout />
            </PrivateRoute>
          }
        >
          <Route
            path="dashboard"
            element={<SuperAdminDashboard />}
          />

          <Route
            path="users"
            element={<UsersList />}
          />

          <Route
            path="users/:id"
            element={<UserDetail />}
          />

          <Route
            path="admins"
            element={<AdminsList />}
          />

          <Route
            path="create-admin"
            element={<CreateAdmin />}
          />
        </Route>

        {/* ADMIN */}
        <Route
          path="/admin"
          element={
            <PrivateRoute>
              <AdminLayout />
            </PrivateRoute>
          }
        >
          <Route
            path="dashboard"
            element={<AdminDashboard />}
          />

          <Route
            path="client-details"
            element={<AdminClientDetails />}
          />

          <Route
            path="strategy"
            element={<AdminStrategyPage />}
          />

          <Route
            path="my-strategies"
            element={<AdminMyStrategies />}
          />

          <Route
            path="all-strategies"
            element={<AdminAllStrategies />}
          />

          <Route
            path="strategies/:id"
            element={<AdminStrategyDetail />}
          />

          <Route
            path="all-strategies/:id"
            element={<AdminStrategyDetail />}
          />

          <Route
            path="account"
            element={<AdminAccountSettings />}
          />
        </Route>

      </Routes>

      <ToastContainer
        position="top-right"
        autoClose={3000}
      />

    </Router>
  );
}

export default App;