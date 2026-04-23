import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../../api/api";

export default function AdminMyStrategies() {
  const [strategies, setStrategies] = useState([]);
  const navigate = useNavigate();

  useEffect(() => {
    api.get("admin/strategies/").then((res) => {
      setStrategies(res.data);
    });
  }, []);

  return (
    <div className="admin-card">
      <h2>My Strategies</h2>

      <div className="table-wrapper">
        <table className="admin-table">
          <thead>
            <tr>
              <th>Name</th>
              <th>Symbol</th>
              <th>Created At</th>
              <th>Status</th>
              <th>View</th>
            </tr>
          </thead>

          <tbody>
            {strategies.map((s) => (
              <tr key={s.id}>
                <td>{s.name}</td>
                <td>{s.symbol}</td>
                <td>{new Date(s.created_at).toLocaleDateString()}</td>
                <td>{s.is_active ? "Active" : "Inactive"}</td>
                <td>
                  <button
                    className="admin-button"
                    onClick={() => navigate(`/admin/strategies/${s.id}`)}
                  >
                    View
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}