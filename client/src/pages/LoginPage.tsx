import { useState, type FormEvent } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const successMessage =
    (location.state as { message?: string } | null)?.message || "";

  const [email, setEmail] = useState<string>("");
  const [password, setPassword] = useState<string>("");
  const [error, setError] = useState<string>("");
  const [submitting, setSubmitting] = useState<boolean>(false);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError("");

    if (!email.trim() || !password) {
      setError("Unesite email i lozinku.");
      return;
    }

    setSubmitting(true);
    try {
      const loggedUser = await login({ email: email.trim(), password });

      if (loggedUser.role === "admin") {
        navigate("/admin");
      } else {
        navigate("/profile");
      }
    } catch (err: any) {
      if (err.response?.status === 429) {
        setError(
          err.response?.data?.error ||
            "Nalog je privremeno blokiran na 15 minuta zbog 3 neuspešna pokušaja prijave."
        );
      } else {
        setError(err.response?.data?.error || "Neispravan email ili lozinka.");
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="auth-card">
      <h2>Dobrodošli nazad</h2>
      <p className="subtitle">Prijavi se na svoj planinarski nalog</p>

      {successMessage && <div className="alert-success">{successMessage}</div>}
      {error && <div className="alert-error">{error}</div>}

      <form onSubmit={handleSubmit} className="form-grid">
        <div className="form-group">
          <label>Email</label>
          <input
            type="email"
            placeholder="petar@primer.rs"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
        </div>

        <div className="form-group">
          <label>Lozinka</label>
          <input
            type="password"
            placeholder="••••••••"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
        </div>

        <button type="submit" disabled={submitting} style={{ marginTop: 6 }}>
          {submitting ? "Prijavljivanje..." : "Prijavi se"}
        </button>
      </form>

      <p style={{ marginTop: 18, fontSize: "0.9rem", textAlign: "center" }}>
        Nemaš nalog? <Link to="/register">Registruj se</Link>
      </p>
    </div>
  );
}
