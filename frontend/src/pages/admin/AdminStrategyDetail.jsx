import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import api from "../../api/api";
import "../../styles/admin.css";

export default function AdminStrategyDetail() {
  const { id } = useParams();
  const [strategy, setStrategy] = useState(null);

  useEffect(() => {
    fetchStrategy();
  }, [id]);

  const formatValue = (fieldName, value) => {
    if (
      ["LOT_SIZE", "VOLUME"].includes(fieldName)
    ) {
      return parseInt(value);
    }

    return value;
  };

  const fetchStrategy = async () => {
    try {
      const res = await api.get(
        `admin/strategies/${id}/`
      );

      setStrategy(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  if (!strategy) {
    return (
      <div className="admin-card">
        Loading Strategy...
      </div>
    );
  }

  return (
    <div className="strategy-detail-page">

      <div className="dashboard-hero">
        <h1>{strategy.name}</h1>
        <p>
          Detailed strategy configuration and
          execution conditions
        </p>
      </div>

      <div className="strategy-detail-grid">

        <div className="strategy-detail-item">
          <span>Created By</span>
          <h4>{strategy.admin_name}</h4>
        </div>

        <div className="strategy-detail-item">
          <span>Symbol</span>
          <h4>{strategy.symbol}</h4>
        </div>

        <div className="strategy-detail-item">
          <span>Entry Time</span>
          <h4>{strategy.entry_time}</h4>
        </div>

        <div className="strategy-detail-item">
          <span>Exit Time</span>
          <h4>{strategy.exit_time}</h4>
        </div>

        <div className="strategy-detail-item">
          <span>Status</span>
          <h4>
            {strategy.is_active
              ? "🟢 Active"
              : "🔴 Inactive"}
          </h4>
        </div>

      </div>

      <div className="admin-card">
        <h3>Strategy Conditions</h3>

        <div className="conditions-list">
          {strategy.conditions.map((c, i) => (
            <div
              key={i}
              className="modern-condition-card"
            >

              <div className="condition-top">
                <span
                  className={`condition-badge ${
                    c.condition_type === "ENTRY"
                      ? "entry-badge"
                      : "exit-badge"
                  }`}
                >
                  {c.condition_type}
                </span>

                <span className="condition-field">
                  {c.field_name}
                </span>
              </div>

              <div className="condition-value">
                {c.operator === "RANGE" ? (
                  <>
                    Between{" "}
                    <b>
                      {formatValue(
                        c.field_name,
                        c.range_start
                      )}
                    </b>{" "}
                    and{" "}
                    <b>
                      {formatValue(
                        c.field_name,
                        c.range_end
                      )}
                    </b>
                  </>
                ) : (
                  <>
                    {c.operator}{" "}
                    <b>
                      {formatValue(
                        c.field_name,
                        c.value
                      )}
                    </b>
                  </>
                )}
              </div>

            </div>
          ))}
        </div>
      </div>

    </div>
  );
}