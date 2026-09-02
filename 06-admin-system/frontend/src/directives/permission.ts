// v-permission 指令：v-permission="'system:user:create'"
// 当前用户缺少权限时直接把元素从 DOM 移除，实现按钮级权限控制
import type { Directive, DirectiveBinding } from "vue";
import { useAuthStore } from "../stores/auth";
import { hasPermission } from "../utils/permission";

export const permission: Directive<HTMLElement, string> = {
  mounted(el: HTMLElement, binding: DirectiveBinding<string>) {
    const auth = useAuthStore();
    if (!hasPermission(auth.permissions, binding.value)) {
      el.parentNode?.removeChild(el);
    }
  },
};
