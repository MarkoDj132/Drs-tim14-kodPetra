import api from "./axios";
import type { LoginPayload, LoginResponse, RegisterPayload, User } from "../types/auth";

export const registerUser = (data: RegisterPayload) =>
  api.post<User>("/api/auth/register", data);

export const loginUser = (credentials: LoginPayload) =>
  api.post<LoginResponse>("/api/auth/login", credentials);

export const logoutUser = () =>
  api.post<{ message: string }>("/api/auth/logout");

export const getMe = () =>
  api.get<User>("/api/auth/me");
