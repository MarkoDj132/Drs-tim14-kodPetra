import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { registerUser } from "../api/authApi";
import type { RegisterPayload } from "../types/auth";

export default function RegisterPage() {
  const navigate = useNavigate();

  const [formData, setFormData] = useState<RegisterPayload>({
    first_name: "",
    last_name: "",
    email: "",
    password: "",
    birth_date: "",
    gender: "M",
    country: "",
    street: "",
    number: "",
  });

  const [error, setError] = useState<string>("");
  const [submitting, setSubmitting] = useState<boolean>(false);

  const handleChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>
  ) => {
    setFormData((prev) => ({ ...prev, [e.target.name]: e.target.value }));
  };

  const validate = (): string | null => {
    if (
      !formData.first_name.trim() ||
      !formData.last_name.trim() ||
      !formData.email.trim() ||
      !formData.birth_date ||
      !formData.gender ||
      !formData.country.trim() ||
      !formData.street.trim() ||
      !formData.number.trim()
    ) {
      return "Sva polja su obavezna.";
    }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email)) {
      return "Unesite ispravnu email adresu.";
    }
    if (formData.password.length < 8) {
      return "Lozinka mora imati najmanje 8 karaktera.";
    }
    return null;
  };

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError("");

    const validationError = validate();
    if (validationError) {
      setError(validationError);
      return;
    }

    setSubmitting(true);
    try {
      await registerUser(formData);
      navigate("/login", {
        state: { message: "Registracija uspešna! Sada možete da se prijavite." },
      });
    } catch (err: any) {
      setError(err.response?.data?.error || "Greška prilikom registracije.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="auth-card">
      <h2>Kreiraj nalog</h2>
      <p className="subtitle">Pridruži se platformi za planinarske staze</p>

      {error && <div className="alert-error">{error}</div>}

      <form onSubmit={handleSubmit} className="form-grid">
        <div className="form-row">
          <div className="form-group">
            <label>Ime</label>
            <input
              name="first_name"
              placeholder="Petar"
              value={formData.first_name}
              onChange={handleChange}
              required
            />
          </div>
          <div className="form-group">
            <label>Prezime</label>
            <input
              name="last_name"
              placeholder="Petrović"
              value={formData.last_name}
              onChange={handleChange}
              required
            />
          </div>
        </div>

        <div className="form-group">
          <label>Email</label>
          <input
            name="email"
            type="email"
            placeholder="petar@primer.rs"
            value={formData.email}
            onChange={handleChange}
            required
          />
        </div>

        <div className="form-group">
          <label>Lozinka</label>
          <input
            name="password"
            type="password"
            placeholder="Najmanje 8 karaktera"
            value={formData.password}
            onChange={handleChange}
            minLength={8}
            required
          />
        </div>

        <div className="form-row">
          <div className="form-group">
            <label>Datum rođenja</label>
            <input
              name="birth_date"
              type="date"
              value={formData.birth_date}
              onChange={handleChange}
              required
            />
          </div>
          <div className="form-group">
            <label>Pol</label>
            <select name="gender" value={formData.gender} onChange={handleChange}>
              <option value="M">Muški</option>
              <option value="Z">Ženski</option>
              <option value="Ostalo">Ostalo</option>
            </select>
          </div>
        </div>

        <div className="form-group">
          <label>Država</label>
          <input
            name="country"
            placeholder="Srbija"
            value={formData.country}
            onChange={handleChange}
            required
          />
        </div>

        <div className="form-row" style={{ gridTemplateColumns: "2fr 1fr" }}>
          <div className="form-group">
            <label>Ulica</label>
            <input
              name="street"
              placeholder="Bulevar oslobođenja"
              value={formData.street}
              onChange={handleChange}
              required
            />
          </div>
          <div className="form-group">
            <label>Broj</label>
            <input
              name="number"
              placeholder="12"
              value={formData.number}
              onChange={handleChange}
              required
            />
          </div>
        </div>

        <button type="submit" disabled={submitting} style={{ marginTop: 6 }}>
          {submitting ? "Kreiranje naloga..." : "Registruj se"}
        </button>
      </form>

      <p style={{ marginTop: 18, fontSize: "0.9rem", textAlign: "center" }}>
        Već imaš nalog? <Link to="/login">Prijavi se</Link>
      </p>
    </div>
  );
}
