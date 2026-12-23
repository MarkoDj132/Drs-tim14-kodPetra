import api from "./axios";
import type { RegisterPayload, RoleRequest, User } from "../types/auth";

export type UpdateProfilePayload = Partial<RegisterPayload>;

export const updateProfile = (data: UpdateProfilePayload) =>
  api.put<User>("/api/users/me", data);

export const uploadProfileImage = (file: File) => {
  const formData = new FormData();
  formData.append("image", file);
  return api.post<User>("/api/users/me/image", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
};

export const createRoleRequest = () =>
  api.post<RoleRequest>("/api/users/me/role-request");

export const getMyRoleRequest = () =>
  api.get<RoleRequest | null>("/api/users/me/role-request");
