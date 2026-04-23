import { useEffect, useState } from "react";
import api from "../../api/api";

export default function AdminClientDetails() {
  const [clients, setClients] = useState([]);

  useEffect(() => {
    api.get("admin/clients/").then((res) => {
      setClients(res.data);
    });
  }, []);

  return (
    <div className="admin-card">
      <h2>Client Details</h2>

      <div className="table-wrapper">
        <table className="admin-table">
          <thead>
            <tr>
              <th>Name</th>
              <th>Email</th>
              <th>Phone</th>
            </tr>
          </thead>

          <tbody>
            {clients.map((c) => (
              <tr key={c.id}>
                <td>{c.username}</td>
                <td>{c.email}</td>
                <td>{c.phone}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}