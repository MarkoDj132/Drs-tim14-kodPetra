import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate("/register");
  };

  return (
    <nav className="navbar">
      <Link to={user ? "/profile" : "/register"} className="navbar-brand">
        Planinarske staze
      </Link>

      <div className="navbar-links">
        {!user ? (
          <>
            <Link to="/register">Registracija</Link>
            <Link to="/login">Prijava</Link>
          </>
        ) : (
          <>
            <Link to="/profile">
              Moj profil ({user.first_name}){" "}
              <span className="badge">{user.role}</span>
            </Link>
            {user.role === "admin" && <Link to="/admin">Admin panel</Link>}
            <button onClick={handleLogout} className="btn-danger">
              Odjavi se
            </button>
          </>
        )}
      </div>
    </nav>
  );
}
