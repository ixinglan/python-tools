// 前端与后端接口对应的 TypeScript 类型

export interface RoleBrief {
  id: number;
  name: string;
  code: string;
}

export interface User {
  id: number;
  username: string;
  display_name: string;
  email: string | null;
  is_active: boolean;
  org_id: number | null;
  org_name: string | null;
  roles: RoleBrief[];
  created_at: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface MenuNode {
  id: number;
  title: string;
  path: string;
  icon: string;
  parent_id: number | null;
  sort_order: number;
  visible: boolean;
  type: string;
  permission: string | null;
  children?: MenuNode[];
}

export interface UserPage {
  items: User[];
  total: number;
  page: number;
  page_size: number;
}

export interface OrgNode {
  id: number;
  name: string;
  parent_id: number | null;
  sort_order: number;
  children?: OrgNode[];
}

export interface Role {
  id: number;
  name: string;
  code: string;
  description: string;
  menu_ids: number[];
}
