import { useState } from "react";
import api from "../../api/api";
import "../../styles/superadmin.css";

function CreateAdmin() {
  const [form, setForm] = useState({
    username: "",
    email: "",
    phone: "",
    password: ""
  });

  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();

    setMessage("");
    setError("");

    try {
      const res = await api.post(
        "super-admin/create-admin/",
        form
      );

      setMessage(res.data.message);

      setForm({
        username: "",
        email: "",
        phone: "",
        password: ""
      });

    } catch (err) {
      setError(
        err.response?.data?.detail ||
        err.response?.data?.error ||
        "Failed to create admin"
      );
    }
  };

  return (
    <div className="superadmin-page">
      <h2>Create Admin</h2>

      <form
        className="superadmin-form"
        onSubmit={handleSubmit}
      >
        <input
          placeholder="Username"
          value={form.username}
          onChange={(e) =>
            setForm({
              ...form,
              username: e.target.value
            })
          }
          required
        />

        <input
          type="email"
          placeholder="Email"
          value={form.email}
          onChange={(e) =>
            setForm({
              ...form,
              email: e.target.value
            })
          }
          required
        />

        <input
          placeholder="Phone"
          value={form.phone}
          onChange={(e) =>
            setForm({
              ...form,
              phone: e.target.value
            })
          }
          required
        />

        <input
          type="password"
          placeholder="Password"
          value={form.password}
          onChange={(e) =>
            setForm({
              ...form,
              password: e.target.value
            })
          }
          required
        />

        <button
          className="superadmin-btn"
          type="submit"
        >
          Create Admin
        </button>
      </form>

      {message && (
        <p style={{ color: "green", marginTop: "15px" }}>
          {message}
        </p>
      )}

      {error && (
        <p style={{ color: "red", marginTop: "15px" }}>
          {error}
        </p>
      )}
    </div>
  );
}

export default CreateAdmin;