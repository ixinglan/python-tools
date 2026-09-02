import { describe, expect, it } from "vitest";
import { hasPermission } from "./permission";

describe("hasPermission", () => {
  it("no required permission means allowed", () => {
    expect(hasPermission([], undefined)).toBe(true);
  });

  it("returns true when permission exists", () => {
    expect(hasPermission(["system:user:create"], "system:user:create")).toBe(true);
  });

  it("returns false when permission missing", () => {
    expect(hasPermission(["system:user:view"], "system:user:create")).toBe(false);
  });
});
