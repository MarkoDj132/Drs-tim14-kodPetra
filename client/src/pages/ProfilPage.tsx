import { useEffect, useState, type ChangeEvent, type FormEvent } from "react";
import {
  createRoleRequest,
  getMyRoleRequest,
  updateProfile,
  uploadProfileImage,
} from "../api/userApi";
import { useAuth } from "../context/AuthContext";
import type { RoleRequest } from "../types/auth";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:5000";
const ALLOWED_IMAGE_TYPES = [
  "image/png",
  "image/jpeg",
  "image/jpg",
  "image/gif",
  "image/webp",
];
const MAX_IMAGE_SIZE = 5 * 1024 * 1024; // 5 MB

export default function ProfilePage() {
  const { user, setUser, refreshUser, socket } = useAuth();

  const [formData, setFormData] = useState({
    first_name: "",
    last_name: "",
    email: "",
    birth_date: "",
    gender: "M",
    country: "",
    street: "",
    number: "",
    password: "",
  });

  const [roleRequest, setRoleRequest] = useState<RoleRequest | null>(null);
  const [message, setMessage] = useState<string>("");
  const [error, setError] = useState<string>("");
  const [saving, setSaving] = useState<boolean>(false);
  const [uploading, setUploading] = useState<boolean>(false);
  const [requestingRole, setRequestingRole] = useState<boolean>(false);

  useEffect(() => {
    if (user) {
      setFormData({
        first_name: user.first_name || "",
        last_name: user.last_name || "",
        email: user.email || "",
        birth_date: user.birth_date || "",
        gender: user.gender || "M",
        country: user.country || "",
        street: user.street || "",
        number: user.number || "",
        password: "",
      });
    }
  }, [user]);

  useEffect(() => {
    if (user?.role === "planinar") {
      getMyRoleRequest()
        .then((res) => setRoleRequest(res.data))
        .catch(() => {});
    }
  }, [user?.role]);

  useEffect(() => {
    if (!socket) return;

    const handleRoleDecided = (updatedRequest: RoleRequest) => {
      setRoleRequest(updatedRequest);
      if (updatedRequest.status === "approved") {
        setMessage("Vaš zahtev za ulogu autora je odobren!");
        refreshUser();
      } else if (updatedRequest.status === "rejected") {
        setError(
          `Zahtev za ulogu autora je odbijen.${
            updatedRequest.reason ? ` Razlog: ${updatedRequest.reason}` : ""
          }`
        );
      }
    };

    socket.on("role_request_decided", handleRoleDecided);
    return () => {
      socket.off("role_request_decided", handleRoleDecided);
    };
  }, [socket, refreshUser]);

  const handleChange = (
    e: ChangeEvent<HTMLInputElement | HTMLSelectElement>
  ) => {
    setFormData((prev) => ({ ...prev, [e.target.name]: e.target.value }));
  };

  const handleProfileSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setMessage("");
    setError("");

    if (formData.password && formData.password.length < 8) {
      setError("Nova lozinka mora imati najmanje 8 karaktera.");
      return;
    }

    const payload: Record<string, string> = {
      first_name: formData.first_name,
      last_name: formData.last_name,
      email: formData.email,
      birth_date: formData.birth_date,
      gender: formData.gender,
      country: formData.country,
      street: formData.street,
      number: formData.number,
    };

    if (formData.password.trim()) {
      payload.password = formData.password;
    }

    setSaving(true);
    try {
      const res = await updateProfile(payload);
      setUser(res.data);
      localStorage.setItem("user", JSON.stringify(res.data));
      setFormData((prev) => ({ ...prev, password: "" }));
      setMessage("Profil je uspešno ažuriran.");
    } catch (err: any) {
      setError(err.response?.data?.error || "Greška pri izmeni profila.");
    } finally {
      setSaving(false);
    }
  };

  const handleImageUpload = async (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setMessage("");
    setError("");

    if (!ALLOWED_IMAGE_TYPES.includes(file.type)) {
      setError("Dozvoljeni formati slike su: png, jpg, jpeg, gif, webp.");
      return;
    }
    if (file.size > MAX_IMAGE_SIZE) {
      setError("Maksimalna veličina slike je 5 MB.");
      return;
    }

    setUploading(true);
    try {
      const res = await uploadProfileImage(file);
      setUser(res.data);
      localStorage.setItem("user", JSON.stringify(res.data));
      setMessage("Profilna slika je uspešno sačuvana.");
    } catch (err: any) {
      setError(err.response?.data?.error || "Greška pri slanju slike.");
    } finally {
      setUploading(false);
    }
  };

  const handleRoleRequest = async () => {
    setMessage("");
    setError("");
    setRequestingRole(true);
    try {
      const res = await createRoleRequest();
      setRoleRequest(res.data);
      setMessage("Zahtev za ulogu autora je uspešno poslat administratoru.");
    } catch (err: any) {
      setError(err.response?.data?.error || "Greška pri slanju zahteva.");
    } finally {
      setRequestingRole(false);
    }
  };

  if (!user) return null;

  return (
    <div className="page-container" style={{ maxWidth: 640 }}>
      {message && <div className="alert-success">{message}</div>}
      {error && <div className="alert-error">{error}</div>}

      {/* Profilna slika */}
      <div className="card" style={{ display: "flex", alignItems: "center", gap: 20 }}>
        {user.image ? (
          <img
            src={`${API_URL}${user.image}`}
            alt="Profilna slika"
            style={{
              width: 96,
              height: 96,
              objectFit: "cover",
              borderRadius: "50%",
              border: "2px solid var(--border)",
            }}
          />
        ) : (
          <div
            style={{
              width: 96,
              height: 96,
              borderRadius: "50%",
              background: "#e6f4ea",
              color: "var(--primary)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              fontWeight: 700,
              fontSize: "1.5rem",
            }}
          >
            {user.first_name[0]}
            {user.last_name[0]}
          </div>
        )}

        <div>
          <h2 style={{ marginBottom: 4 }}>
            {user.first_name} {user.last_name}
          </h2>
          <p className="subtitle" style={{ marginBottom: 10 }}>
            Uloga: <span className="badge">{user.role}</span>
          </p>
          <label style={{ fontSize: "0.88rem", color: "var(--muted)" }}>
            Promeni profilnu sliku (max 5 MB):
            <input
              type="file"
              accept=".png,.jpg,.jpeg,.gif,.webp"
              onChange={handleImageUpload}
              disabled={uploading}
              style={{ marginTop: 6 }}
            />
          </label>
        </div>
      </div>

      {/* Izmena podataka */}
      <div className="card">
        <h3>Lični podaci</h3>
        <form onSubmit={handleProfileSubmit} className="form-grid">
          <div className="form-row">
            <div className="form-group">
              <label>Ime</label>
              <input
                name="first_name"
                value={formData.first_name}
                onChange={handleChange}
                required
              />
            </div>
            <div className="form-group">
              <label>Prezime</label>
              <input
                name="last_name"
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
              value={formData.email}
              onChange={handleChange}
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
                value={formData.street}
                onChange={handleChange}
                required
              />
            </div>
            <div className="form-group">
              <label>Broj</label>
              <input
                name="number"
                value={formData.number}
                onChange={handleChange}
                required
              />
            </div>
          </div>

          <div className="form-group">
            <label>Nova lozinka (opciono)</label>
            <input
              name="password"
              type="password"
              placeholder="Ostavi prazno ako ne menjaš lozinku"
              value={formData.password}
              onChange={handleChange}
            />
          </div>

          
            <button type="submit" disabled={saving} style={{ marginTop: 6 }}>
            {saving ? "Čuvanje..." : "Sačuvaj izmene"}
          </button>
        </form>
      </div>

      {/* Zahtev za ulogu autora - samo za planinara */}
      {user.role === "planinar" && (
        <div className="card">
          <h3>Postani autor staza</h3>
          <p className="subtitle">
            Kao autor možeš da dodaješ i uređuješ nove planinarske staze na platformi.
          </p>

          {roleRequest ? (
            <div>
              <p style={{ marginBottom: 10 }}>
                Status poslednjeg zahteva:{" "}
                <span className="badge">{roleRequest.status}</span>
              </p>

              {roleRequest.status === "rejected" && roleRequest.reason && (
                <div className="alert-error">
                  Razlog odbijanja: {roleRequest.reason}
                </div>
              )}

              {roleRequest.status === "rejected" && (
                <button onClick={handleRoleRequest} disabled={requestingRole}>
                  {requestingRole ? "Slanje..." : "Pošalji novi zahtev"}
                </button>
              )}
            </div>
          ) : (
            <button onClick={handleRoleRequest} disabled={requestingRole}>
              {requestingRole ? "Slanje..." : "Zatraži ulogu autora"}
            </button>
          )}
        </div>
      )}
    </div>
  );
}
