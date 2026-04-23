import { useEffect, useState } from "react";
import api from "../../api/api";
import "../../styles/admin.css";
import { toast } from "react-toastify";

const OPERATORS = [">", "<", "=", "RANGE"];

const ENTRY_FIELDS = [
  "OPEN",
  "HIGH",
  "LOW",
  "CLOSE",
  "VOLUME",
  "CANDLE_COUNT",
  "LOT_SIZE",
];

const EXIT_FIELDS = [
  ...ENTRY_FIELDS,
  "TARGET",
  "STOPLOSS",
];

export default function AdminStrategyPage() {
  const [strategy, setStrategy] = useState({
    name: "",
    symbol: "",
    entry_time: "",
    exit_time: "",
  });

  const [conditions, setConditions] = useState([]);
  const [savedStrategies, setSavedStrategies] = useState([]);
  const [editingId, setEditingId] = useState(null);

  useEffect(() => {
    fetchStrategies();
  }, []);

  const fetchStrategies = async () => {
    try {
      const res = await api.get("admin/strategies/");
      setSavedStrategies(res.data);
    } catch {
      toast.error("Failed to load strategies");
    }
  };

  const addCondition = () => {
    setConditions([
      ...conditions,
      {
        condition_type: "ENTRY",
        field_name: "",
        operator: "",
        value: "",
        range_start: "",
        range_end: "",
        order: conditions.length + 1,
      },
    ]);
  };

  const updateCondition = (index, key, value) => {
    const updated = [...conditions];
    updated[index][key] = value;

    if (key === "condition_type") {
      updated[index].field_name = "";
    }

    if (key === "operator") {
      updated[index].value = "";
      updated[index].range_start = "";
      updated[index].range_end = "";
    }

    setConditions(updated);
  };

  const removeCondition = (index) => {
    const updated = conditions.filter((_, i) => i !== index);

    setConditions(
      updated.map((c, i) => ({
        ...c,
        order: i + 1,
      }))
    );
  };

  const resetForm = () => {
    setStrategy({
      name: "",
      symbol: "",
      entry_time: "",
      exit_time: "",
    });

    setConditions([]);
    setEditingId(null);
  };

  const saveStrategy = async () => {
    try {
      const payload = {
        ...strategy,
        conditions,
      };

      if (editingId) {
        await api.put(
          `admin/strategies/${editingId}/update/`,
          payload
        );
        toast.success("Strategy updated successfully");
      } else {
        await api.post(
          "admin/strategies/create/",
          payload
        );
        toast.success("Strategy created successfully");
      }

      resetForm();
      fetchStrategies();

    } catch {
      toast.error("Failed to save strategy");
    }
  };

  const editStrategy = (strategyData) => {
    setEditingId(strategyData.id);

    setStrategy({
      name: strategyData.name,
      symbol: strategyData.symbol,
      entry_time: strategyData.entry_time,
      exit_time: strategyData.exit_time,
    });

    setConditions(strategyData.conditions || []);
  };

  const deleteStrategy = async (id) => {
    try {
      await api.delete(
        `admin/strategies/${id}/delete/`
      );

      toast.success("Strategy deleted");
      fetchStrategies();

    } catch {
      toast.error("Delete failed");
    }
  };

  const toggleStrategy = async (id) => {
    try {
      await api.patch(
        `admin/strategies/${id}/toggle/`
      );

      toast.success("Strategy status updated");
      fetchStrategies();

    } catch {
      toast.error("Toggle failed");
    }
  };

  return (
    <div className="strategy-page">

      <div className="admin-account-header">
        <h1>Strategy Management</h1>
        <p>Create and manage live trading strategies</p>
      </div>

      <div className="strategy-card">

        <div className="strategy-section">
          <h3>
            {editingId ? "Edit Strategy" : "Create Strategy"}
          </h3>

          <div className="strategy-grid">

            <div className="form-group">
              <label>Strategy Name</label>
              <input
                className="strategy-input"
                value={strategy.name}
                onChange={(e) =>
                  setStrategy({
                    ...strategy,
                    name: e.target.value,
                  })
                }
              />
            </div>

            <div className="form-group">
              <label>Symbol</label>
              <input
                className="strategy-input"
                value={strategy.symbol}
                onChange={(e) =>
                  setStrategy({
                    ...strategy,
                    symbol: e.target.value,
                  })
                }
              />
            </div>

            <div className="form-group">
              <label>Entry Time</label>
              <input
                type="time"
                step="1"
                className="strategy-input"
                value={strategy.entry_time}
                onChange={(e) =>
                  setStrategy({
                    ...strategy,
                    entry_time: e.target.value,
                  })
                }
              />
            </div>

            <div className="form-group">
              <label>Exit Time</label>
              <input
                type="time"
                step="1"
                className="strategy-input"
                value={strategy.exit_time}
                onChange={(e) =>
                  setStrategy({
                    ...strategy,
                    exit_time: e.target.value,
                  })
                }
              />
            </div>

          </div>
        </div>

        <div className="strategy-section">
          <div className="conditions-header">
            <h3>Conditions</h3>

            <button
              className="strategy-btn strategy-btn-secondary"
              onClick={addCondition}
            >
              + Add Condition
            </button>
          </div>

          {conditions.map((condition, index) => (
            <div key={index} className="condition-box">
              <div className="condition-row">

                <select
                  className="strategy-select"
                  value={condition.condition_type}
                  onChange={(e) =>
                    updateCondition(
                      index,
                      "condition_type",
                      e.target.value
                    )
                  }
                >
                  <option value="ENTRY">ENTRY</option>
                  <option value="EXIT">EXIT</option>
                </select>

                <select
                  className="strategy-select"
                  value={condition.field_name}
                  onChange={(e) =>
                    updateCondition(
                      index,
                      "field_name",
                      e.target.value
                    )
                  }
                >
                  <option value="">Select Field</option>

                  {(condition.condition_type === "ENTRY"
                    ? ENTRY_FIELDS
                    : EXIT_FIELDS
                  ).map((field) => (
                    <option key={field}>
                      {field}
                    </option>
                  ))}
                </select>

                <select
                  className="strategy-select"
                  value={condition.operator}
                  onChange={(e) =>
                    updateCondition(
                      index,
                      "operator",
                      e.target.value
                    )
                  }
                >
                  <option value="">Operator</option>

                  {OPERATORS.map((op) => (
                    <option key={op}>
                      {op}
                    </option>
                  ))}
                </select>

               {condition.operator === "RANGE" ? (
  <>
    <input
      type="number"
      step={
        ["LOT_SIZE", "VOLUME"].includes(
          condition.field_name
        )
          ? "1"
          : "0.01"
      }
      className="strategy-input"
      placeholder="From"
      value={condition.range_start}
      onChange={(e) =>
        updateCondition(
          index,
          "range_start",
          e.target.value
        )
      }
    />

    <input
      type="number"
      step={
        ["LOT_SIZE", "VOLUME"].includes(
          condition.field_name
        )
          ? "1"
          : "0.01"
      }
      className="strategy-input"
      placeholder="To"
      value={condition.range_end}
      onChange={(e) =>
        updateCondition(
          index,
          "range_end",
          e.target.value
        )
      }
    />
  </>
) : (
  <input
    type="number"
    step={
      ["LOT_SIZE", "VOLUME"].includes(
        condition.field_name
      )
        ? "1"
        : "0.01"
    }
    className="strategy-input"
    placeholder="Value"
    value={condition.value}
    onChange={(e) =>
      updateCondition(
        index,
        "value",
        e.target.value
      )
    }
  />
)}

                <button
                  className="strategy-btn strategy-btn-danger"
                  onClick={() => removeCondition(index)}
                >
                  Delete
                </button>

              </div>
            </div>
          ))}
        </div>

        <div className="strategy-actions">
          <button
            className="strategy-btn strategy-btn-primary"
            onClick={saveStrategy}
          >
            {editingId ? "Update Strategy" : "Save Strategy"}
          </button>

          {editingId && (
            <button
              className="strategy-btn strategy-btn-secondary"
              onClick={resetForm}
            >
              Cancel Edit
            </button>
          )}
        </div>

      </div>

      <div className="saved-strategies">
        <h3>Saved Strategies</h3>

        {savedStrategies.map((s) => (
          <div
            key={s.id}
            className="saved-strategy-card"
          >
            <h4>{s.name}</h4>

            <p>
              {s.symbol} | {s.entry_time} - {s.exit_time}
            </p>

            <div className="strategy-actions">

              <button
                className="strategy-btn strategy-btn-secondary"
                onClick={() => editStrategy(s)}
              >
                Edit
              </button>

              <button
                className="strategy-btn strategy-btn-secondary"
                onClick={() => toggleStrategy(s.id)}
              >
                {s.is_active ? "Deactivate" : "Activate"}
              </button>

              <button
                className="strategy-btn strategy-btn-danger"
                onClick={() => deleteStrategy(s.id)}
              >
                Delete
              </button>

            </div>
          </div>
        ))}

      </div>

    </div>
  );
}