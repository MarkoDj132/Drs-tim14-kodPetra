import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { io, type Socket } from "socket.io-client";
import { getMe, loginUser, logoutUser } from "../api/authApi";
import type { LoginPayload, User } from "../types/auth";

interface AuthContextType {
  user: User | null;
  token: string | null;
  socket: Socket | null;
  loading: boolean;
  login: (credentials: LoginPayload) => Promise<User>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<void>;
  setUser: (user: User | null) => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:5000";

export const AuthProvider = ({ children }: { children: ReactNode }) => {
  const [user, setUser] = useState<User | null>(() => {
    const saved = localStorage.getItem("user");
    return saved ? JSON.parse(saved) : null;
  });
  const [token, setToken] = useState<string | null>(() =>
    localStorage.getItem("access_token")
  );
  const [socket, setSocket] = useState<Socket | null>(null);
  const [loading, setLoading] = useState<boolean>(true);

  // Konektovanje Socket.IO čim postoji validan token
  useEffect(() => {
    if (!token) {
      if (socket) {
        socket.disconnect();
        setSocket(null);
      }
      return;
    }

    const newSocket = io(API_URL, {
      auth: { token },
    });

    setSocket(newSocket);

    return () => {
      newSocket.disconnect();
    };
  }, [token]);

  // Provera sesije pri osvežavanju stranice
  useEffect(() => {
    const initAuth = async () => {
      if (!token) {
        setLoading(false);
        return;
      }
      try {
        const res = await getMe();
        setUser(res.data);
        localStorage.setItem("user", JSON.stringify(res.data));
      } catch {
        // Interceptor na 401 već briše token i preusmerava
      } finally {
        setLoading(false);
      }
    };

    initAuth();
  }, [token]);

  const login = async (credentials: LoginPayload): Promise<User> => {
    const res = await loginUser(credentials);
    const { access_token, user: loggedUser } = res.data;

    localStorage.setItem("access_token", access_token);
    localStorage.setItem("user", JSON.stringify(loggedUser));
    setToken(access_token);
    setUser(loggedUser);

    return loggedUser;
  };

  const logout = async () => {
    try {
      await logoutUser();
    } catch {
      // Čak i ako je token u međuvremenu istekao, čistimo lokalno stanje
    } finally {
      if (socket) {
        socket.disconnect();
        setSocket(null);
      }
      localStorage.removeItem("access_token");
      localStorage.removeItem("user");
      setToken(null);
      setUser(null);
    }
  };

  const refreshUser = async () => {
    const res = await getMe();
    setUser(res.data);
    localStorage.setItem("user", JSON.stringify(res.data));
  };

  return (
    <AuthContext.Provider
      value={{ user, token, socket, loading, login, logout, refreshUser, setUser }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth mora da se koristi unutar AuthProvider-a");
  return ctx;
};
