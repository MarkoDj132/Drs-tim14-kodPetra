import { useEffect, useState } from "react";
import {
  approveRoleRequest,
  deleteUser,
  downloadAdminReport,
  getAdminStats,
  getAllUsers,
  getRoleRequests,
  rejectRoleRequest,
  type PlatformStats,
} from "../api/adminApi";
import { useAuth } from "../context/AuthContext";
import type { RoleRequest, User } from "../types/auth";

export default function AdminPage() {
  const { user: currentUser, socket } = useAuth();

  const [users, setUsers] = useState<User[]>([]);
  const [requests, setRequests] = useState<RoleRequest[]>([]);
  const [stats, setStats] = useState<PlatformStats | null>(null);

  // Razlozi odbijanja po ID-u zahteva
  const [rejectReasons, setRejectReasons] = useState<Record<number, string>>({});
  const [rejectingId, setRejectingId] = useState<number | null>(null);

  const [message, setMessage] = useState<string>("");
  const [error, setError] = useState<string>("");
  const [downloadingPdf, setDownloadingPdf] = useState<boolean>(false);

  const loadData = async () => {
    try {
      const [usersRes, reqRes, statsRes] = await Promise.all([
        getAllUsers(),
        getRoleRequests("pending"),
        getAdminStats(),
      ]);
      setUsers(usersRes.data);
      setRequests(reqRes.data);
      setStats(statsRes.data);
    } catch (err: any) {
      setError(err.response?.data?.error || "Greška pri učitavanju admin podataka.");
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  // Real-time osluškivanje novih zahteva za ulogu autora
  useEffect(() => {
    if (!socket) return;

    const handleNewRoleRequest = (newReq: RoleRequest) => {
      setRequests((prev) => {
        if (prev.some((r) => r.id === newReq.id)) return prev;
        return [newReq, ...prev];
      });
      setMessage("Stigao je novi zahtev za ulogu autora!");
    };

    socket.on("role_request_created", handleNewRoleRequest);
    return () => {
      socket.off("role_request_created", handleNewRoleRequest);
    };
  }, [socket]);

  const handleDeleteUser = async (targetUser: User) => {
    if (targetUser.id === currentUser?.id) return;
    if (!window.confirm(`Obrisati korisnika ${targetUser.email}?`)) return;

    setMessage("");
    setError("");
    try {
      await deleteUser(targetUser.id);
      setUsers((prev) => prev.filter((u) => u.id !== targetUser.id));
      const statsRes = await getAdminStats();
      setStats(statsRes.data);
      setMessage(`Korisnik ${targetUser.email} je obrisan.`);
    } catch (err: any) {
      setError(err.response?.data?.error || "Greška pri brisanju korisnika.");
    }
  };

  const handleApprove = async (requestId: number) => {
    setMessage("");
    setError("");
    try {
      await approveRoleRequest(requestId);
      setRequests((prev) => prev.filter((r) => r.id !== requestId));
      await loadData();
      setMessage("Zahtev je odobren, korisnik je sada autor.");
    } catch (err: any) {
      setError(err.response?.data?.error || "Greška pri odobravanju zahteva.");
    }
  };

  const handleReject = async (requestId: number) => {
    const reason = (rejectReasons[requestId] || "").trim();
    if (!reason) {
      setError("Morate uneti razlog odbijanja zahteva.");
      return;
    }

    setMessage("");
    setError("");
    try {
      await rejectRoleRequest(requestId, reason);
      setRequests((prev) => prev.filter((r) => r.id !== requestId));
      setRejectingId(null);
      setRejectReasons((prev) => {
        const copy = { ...prev };
        delete copy[requestId];
        return copy;
      });
      setMessage("Zahtev je odbijen i obaveštenje je poslato korisniku.");
    } catch (err: any) {
      setError(err.response?.data?.error || "Greška pri odbijanju zahteva.");
    }
  };

  const handleDownloadPdf = async () => {
    setMessage("");
    setError("");
    setDownloadingPdf(true);
    try {
      const res = await downloadAdminReport();
      const url = window.URL.createObjectURL(new Blob([res.data], { type: "application/pdf" }));
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", "izvestaj-platforme.pdf");
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch (err: any) {
      setError("Greška pri preuzimanju PDF izveštaja.");
    } finally {
      setDownloadingPdf(false);
    }
  };

  return (
    <div style={{ maxWidth: 900, margin: "30px auto", padding: 20 }}>
      <h2>Admin panel</h2>

      {message && <div style={{ color: "green", marginBottom: 12 }}>{message}</div>}
      {error && <div style={{ color: "crimson", marginBottom: 12 }}>{error}</div>}

      {/* Statistika i PDF izveštaj */}
      <section style={{ marginBottom: 30, padding: 16, border: "1px solid #ddd" }}>
        <h3>Statistika platforme</h3>
        {stats ? (
          <div style={{ display: "flex", gap: 24, marginBottom: 12 }}>
            <span>Planinari: <strong>{stats.planinari}</strong></span>
            <span>Autori: <strong>{stats.autori}</strong></span>
            <span>Ukupno korisnika: <strong>{stats.planinari + stats.autori}</strong></span>
            <span>Staze: <strong>{stats.staze}</strong></span>
          </div>
        ) : (
          <p>Učitavanje statistike...</p>
        )}
        <button onClick={handleDownloadPdf} disabled={downloadingPdf}>
          {downloadingPdf ? "Generisanje PDF-a..." : "Preuzmi PDF izveštaj"}
        </button>
      </section>

      {/* Zahtevi za promenu uloge u autora (uživo) */}
      <section style={{ marginBottom: 30 }}>
        <h3>Zahtevi za ulogu autora na čekanju ({requests.length})</h3>
        {requests.length === 0 ? (
          <p>Trenutno nema zahteva na čekanju.</p>
        ) : (
          <div style={{ display: "grid", gap: 12 }}>
            {requests.map((req) => (
              <div
                key={req.id}
                style={{ padding: 12, border: "1px solid #ccc", borderRadius: 6 }}
              >
                <div>
                  <strong>
                    {req.user
                      ? `${req.user.first_name} ${req.user.last_name} (${req.user.email})`
                      : `Korisnik #${req.user_id}`}
                  </strong>{" "}
                  — poslato: {new Date(req.created_at).toLocaleString()}
                </div>

                <div style={{ marginTop: 10, display: "flex", gap: 8, flexWrap: "wrap" }}>
                  <button onClick={() => handleApprove(req.id)}>Odobri</button>
                  <button
                    onClick={() =>
                      setRejectingId(rejectingId === req.id ? null : req.id)
                    }
                  >
                    Odbij
                  </button>
                </div>

                {rejectingId === req.id && (
                  <div style={{ marginTop: 10, display: "flex", gap: 8 }}>
                    <input
                      type="text"
                      placeholder="Unesi razlog odbijanja..."
                      value={rejectReasons[req.id] || ""}
                      onChange={(e) =>
                        setRejectReasons((prev) => ({
                          ...prev,
                          [req.id]: e.target.value,
                        }))
                      }
                      style={{ flex: 1 }}
                    />
                    <button onClick={() => handleReject(req.id)}>
                      Potvrdi odbijanje
                    </button>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Lista svih korisnika */}
      <section>
        <h3>Svi korisnici ({users.length})</h3>
        <table style={{ width: "100%", borderCollapse: "collapse" }}>
          <thead>
            <tr style={{ textAlign: "left", borderBottom: "1px solid #ccc" }}>
              <th>ID</th>
              <th>Ime i prezime</th>
              <th>Email</th>
              <th>Uloga</th>
              <th>Akcija</th>
            </tr>
          </thead>
          <tbody>
            {users.map((u) => (
              <tr key={u.id} style={{ borderBottom: "1px solid #eee" }}>
                <td>{u.id}</td>
                <td>{u.first_name} {u.last_name}</td>
                <td>{u.email}</td>
                <td>{u.role}</td>
                <td>
                  {u.id !== currentUser?.id ? (
                    <button onClick={() => handleDeleteUser(u)}>Obriši</button>
                  ) : (
                    <span>(Trenutni nalog)</span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </div>
  );
}
