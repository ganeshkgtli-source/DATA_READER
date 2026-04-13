import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import api from "../../api/api";
import "../../styles/superadmin.css";

function UserDetail() {
  const { id } = useParams();
  const [user, setUser] = useState(null);

  useEffect(() => {
    fetchUserDetail();
  }, []);

  const fetchUserDetail = async () => {
    try {
      const res = await api.get(`super-admin/users/${id}/`);
      setUser(res.data);
    } catch (err) {
      console.error("Failed to fetch user detail", err);
    }
  };

  if (!user) {
    return <p>Loading user details...</p>;
  }

  return (
    <div className="superadmin-page">
      <h2>User Detail</h2>

      <div className="user-detail-card">

        <div className="user-detail-grid">

          <div className="user-detail-item">
            <strong>Username</strong>
            {user.username}
          </div>

          <div className="user-detail-item">
            <strong>Email</strong>
            {user.email}
          </div>

          <div className="user-detail-item">
            <strong>Phone</strong>
            {user.phone}
          </div>

          <div className="user-detail-item">
            <strong>Role</strong>
            {user.role}
          </div>

          <div className="user-detail-item">
            <strong>Active</strong>
            {user.is_active ? "Yes" : "No"}
          </div>

          <div className="user-detail-item">
            <strong>Email Verified</strong>
            {user.is_email_verified ? "Yes" : "No"}
          </div>

          <div className="user-detail-item">
            <strong>Date Joined</strong>
            {new Date(user.date_joined).toLocaleString()}
          </div>

        </div>

        <h3 style={{ marginTop: "30px" }}>Broker Credentials</h3>

        <div className="user-detail-grid">

          <div className="user-detail-item">
            <strong>Client ID</strong>
            {user.broker_credentials?.client_id || "-"}
          </div>

          <div className="user-detail-item">
            <strong>API Key</strong>
            {  "*************"   || "-"}
          </div>

          <div className="user-detail-item">
            <strong>API Secret</strong>
            { "*************" || "-"}
          </div>

        </div>

        <h3 style={{ marginTop: "30px" }}>Subscription</h3>

        <div className="user-detail-grid">

          <div className="user-detail-item">
            <strong>Plan</strong>
            {user.subscription?.plan || "-"}
          </div>

          <div className="user-detail-item">
            <strong>Subscription Active</strong>
            {user.subscription?.active ? "Yes" : "No"}
          </div>

          <div className="user-detail-item">
            <strong>Expiry Date</strong>
            {user.subscription?.expiry_date
              ? new Date(user.subscription.expiry_date).toLocaleString()
              : "-"}
          </div>

        </div>

        <h3 style={{ marginTop: "30px" }}>Broker Session</h3>

        <div className="user-detail-grid">

          <div className="user-detail-item">
            <strong>Access Token Present</strong>
            {user.broker_session?.access_token_present ? "Yes" : "No"}
          </div>

          <div className="user-detail-item">
            <strong>Expires At</strong>
            {user.broker_session?.expires_at
              ? new Date(user.broker_session.expires_at).toLocaleString()
              : "-"}
          </div>

          <div className="user-detail-item">
            <strong>Dhan Client ID</strong>
            {user.broker_session?.dhan_client_id || "-"}
          </div>

          <div className="user-detail-item">
            <strong>Dhan Client Name</strong>
            {user.broker_session?.dhan_client_name || "-"}
          </div>

          <div className="user-detail-item">
            <strong>Dhan UCC</strong>
            {user.broker_session?.dhan_client_ucc || "-"}
          </div>

          <div className="user-detail-item">
            <strong>Power of Attorney</strong>
            {user.broker_session?.power_of_attorney ? "Yes" : "No"}
          </div>

        </div>

      </div>
    </div>
  );
}

export default UserDetail;