// 按钮权限纯函数：判断权限集合是否包含所需权限
export function hasPermission(permissions: string[], required?: string): boolean {
  if (!required) {
    return true; // 未声明权限的按钮不限制
  }
  return permissions.includes(required);
}
