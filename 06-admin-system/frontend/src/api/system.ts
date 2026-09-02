// 各个模块的 API 调用函数，方便页面直接 import
import client from "./client";
import type { LoginResponse, MenuNode, OrgNode, Role, User, UserPage } from "../types";

export const authApi = {
  login: (username: string, password: string) =>
    client.post<LoginResponse>("/auth/login", { username, password }),
  me: () => client.get<User>("/auth/me"),
  menus: () => client.get<MenuNode[]>("/auth/menus"),
  permissions: () => client.get<string[]>("/auth/permissions"),
};

export const usersApi = {
  list: (params: { keyword?: string; page?: number; page_size?: number } = {}) =>
    client.get<UserPage>("/users", { params }),
  create: (data: Record<string, unknown>) => client.post<User>("/users", data),
  update: (id: number, data: Record<string, unknown>) => client.put<User>(`/users/${id}`, data),
  remove: (id: number) => client.delete(`/users/${id}`),
};

export const orgsApi = {
  tree: () => client.get<OrgNode[]>("/orgs/tree"),
  create: (data: Record<string, unknown>) => client.post<OrgNode>("/orgs", data),
  update: (id: number, data: Record<string, unknown>) => client.put<OrgNode>(`/orgs/${id}`, data),
  remove: (id: number) => client.delete(`/orgs/${id}`),
};

export const rolesApi = {
  list: () => client.get<Role[]>("/roles"),
  create: (data: Record<string, unknown>) => client.post<Role>("/roles", data),
  update: (id: number, data: Record<string, unknown>) => client.put<Role>(`/roles/${id}`, data),
  remove: (id: number) => client.delete(`/roles/${id}`),
};

export const menusApi = {
  tree: () => client.get<MenuNode[]>("/menus/tree"),
  create: (data: Record<string, unknown>) => client.post<MenuNode>("/menus", data),
  update: (id: number, data: Record<string, unknown>) => client.put<MenuNode>(`/menus/${id}`, data),
  remove: (id: number) => client.delete(`/menus/${id}`),
};
