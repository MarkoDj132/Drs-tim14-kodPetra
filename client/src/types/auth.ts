export type UserRole = "planinar" | "autor" | "admin";

export interface User {
  id: number;
  first_name: string;
  last_name: string;
  email: string;
  birth_date: string; // YYYY-MM-DD
  gender: string;
  country: string;
  street: string;
  number: string;
  role: UserRole;
  image: string | null; // npr. "/uploads/fajl.jpg" ili null
  created_at: string;
}

export interface RegisterPayload {
  first_name: string;
  last_name: string;
  email: string;
  password: string;
  birth_date: string;
  gender: string;
  country: string;
  street: string;
  number: string;
}

export interface LoginPayload {
  email: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  user: User;
}

export type RoleRequestStatus = "pending" | "approved" | "rejected";

export interface RoleRequest {
  id: number;
  user_id: number;
  status: RoleRequestStatus;
  reason: string | null;
  created_at: string;
  user?: User;
}
