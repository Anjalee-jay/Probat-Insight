export const ROLE_ACCESS_STORAGE_KEY = "probat_role_access_matrix";
export const ACTIVE_ROLE_STORAGE_KEY = "probat_active_role";

const DEFAULT_ROLE_ACCESS = [
  {
    id: "super_admin",
    permissions: {
      dashboard: true,
      uploads: true,
      analysis: true,
      reports: true,
      users: true,
      settings: true,
    },
  },
  {
    id: "coach",
    permissions: {
      dashboard: true,
      uploads: true,
      analysis: true,
      reports: true,
      users: false,
      settings: false,
    },
  },
  {
    id: "analyst",
    permissions: {
      dashboard: true,
      uploads: true,
      analysis: true,
      reports: true,
      users: false,
      settings: false,
    },
  },
  {
    id: "viewer",
    permissions: {
      dashboard: true,
      uploads: false,
      analysis: true,
      reports: true,
      users: false,
      settings: false,
    },
  },
];

const PATH_TO_PERMISSION_KEY = [
  ["/dashboard", "dashboard"],
  ["/uploads", "uploads"],
  ["/analyses", "analysis"],
  ["/reports", "reports"],
  ["/users", "users"],
  ["/settings", "settings"],
];

function normalizeRoleId(rawRole) {
  const normalized = String(rawRole || "")
    .trim()
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "_")
    .replace(/^_+|_+$/g, "");

  if (!normalized) {
    return "viewer";
  }

  if (normalized === "admin") {
    return "super_admin";
  }

  return normalized;
}

function getStoredRoleAccessList() {
  if (typeof window === "undefined") {
    return DEFAULT_ROLE_ACCESS;
  }

  try {
    const raw = window.localStorage.getItem(ROLE_ACCESS_STORAGE_KEY);
    if (!raw) {
      return DEFAULT_ROLE_ACCESS;
    }

    const parsed = JSON.parse(raw);
    if (!Array.isArray(parsed) || parsed.length === 0) {
      return DEFAULT_ROLE_ACCESS;
    }

    return parsed;
  } catch {
    return DEFAULT_ROLE_ACCESS;
  }
}

function getActiveRoleOverride() {
  if (typeof window === "undefined") {
    return null;
  }

  const role = window.localStorage.getItem(ACTIVE_ROLE_STORAGE_KEY);
  return role ? normalizeRoleId(role) : null;
}

function getPermissionKeyForPath(pathname) {
  const match = PATH_TO_PERMISSION_KEY.find(([route]) => pathname.startsWith(route));
  return match ? match[1] : null;
}

function getPermissionsForRole(roleId) {
  const roleAccessList = getStoredRoleAccessList();
  const normalizedRoleId = normalizeRoleId(roleId);
  const selectedRole = roleAccessList.find((role) => normalizeRoleId(role?.id) === normalizedRoleId);

  if (selectedRole?.permissions) {
    return selectedRole.permissions;
  }

  const fallbackRole = DEFAULT_ROLE_ACCESS.find((role) => role.id === "viewer");
  return fallbackRole?.permissions || {};
}

export function resolveEffectiveRoleId(userRole) {
  const normalizedUserRole = normalizeRoleId(userRole);

  // Admin can preview role matrices via active-role override in Settings.
  if (normalizedUserRole === "super_admin") {
    return getActiveRoleOverride() || "super_admin";
  }

  return normalizedUserRole;
}

export function canAccessAdminPath(pathname, userRole) {
  const permissionKey = getPermissionKeyForPath(pathname);
  if (!permissionKey) {
    return true;
  }

  const effectiveRoleId = resolveEffectiveRoleId(userRole);
  const permissions = getPermissionsForRole(effectiveRoleId);
  return Boolean(permissions?.[permissionKey]);
}

export function canAccessNavItem(navItemId, userRole) {
  const effectiveRoleId = resolveEffectiveRoleId(userRole);
  const permissions = getPermissionsForRole(effectiveRoleId);

  const map = {
    dashboard: "dashboard",
    uploads: "uploads",
    analyses: "analysis",
    reports: "reports",
    users: "users",
    settings: "settings",
  };

  const permissionKey = map[navItemId];
  if (!permissionKey) {
    return true;
  }

  return Boolean(permissions?.[permissionKey]);
}
