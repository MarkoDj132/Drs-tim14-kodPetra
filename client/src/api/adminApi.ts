import api from "./axios";
import type { RoleRequest, RoleRequestStatus, User } from "../types/auth";

export interface PlatformStats {
  planinari: number;
  autori: number;
  staze: number;
}

export const getAllUsers = () =>
  api.get<User[]>("/api/admin/users");

export const deleteUser = (userId: number) =>
  api.delete<{ message: string }>(`/api/admin/users/${userId}`);

export const getRoleRequests = (status?: RoleRequestStatus) =>
  api.get<RoleRequest[]>("/api/admin/role-requests", {
    params: status ? { status } : undefined,
  });

export const approveRoleRequest = (requestId: number) =>
  api.post<RoleRequest>(`/api/admin/role-requests/${requestId}/approve`);

export const rejectRoleRequest = (requestId: number, reason: string) =>
  api.post<RoleRequest>(`/api/admin/role-requests/${requestId}/reject`, {
    reason,
  });

export const getAdminStats = () =>
  api.get<PlatformStats>("/api/admin/stats");

export const downloadAdminReport = () =>
  api.get<Blob>("/api/admin/report", {
    responseType: "blob",
  });
