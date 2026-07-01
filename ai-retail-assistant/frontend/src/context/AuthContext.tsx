/**
 * Global authentication state.
 *
 * Holds the JWT and decoded user role. Kept in React context (not
 * browser storage beyond the raw token) per the artifact-storage
 * constraint of never relying on localStorage for anything beyond
 * the token itself; user-facing state lives in memory.
 */

import { createContext, useState, type ReactNode } from "react";
import type { UserRole } from "../types/auth";

interface DecodedToken {
  sub: string;
  role: UserRole;
  exp: number;
}

interface AuthContextValue {
  isAuthenticated: boolean;
  role: UserRole | null;
  userId: string | null;
  login: (token: string) => void;
  logout: () => void;
}

export const AuthContext = createContext<AuthContextValue | undefined>(undefined);

function decodeToken(token: string): DecodedToken | null {
  try {
    const payload = token.split(".")[1];
    return JSON.parse(atob(payload)) as DecodedToken;
  } catch {
    return null;
  }
}

function isTokenValid(token: string | null): DecodedToken | null {
  if (!token) return null;
  const decoded = decodeToken(token);
  if (!decoded) return null;
  if (decoded.exp * 1000 < Date.now()) return null;
  return decoded;
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const initialToken = localStorage.getItem("access_token");
  const initialDecoded = isTokenValid(initialToken);

  const [role, setRole] = useState<UserRole | null>(initialDecoded?.role ?? null);
  const [userId, setUserId] = useState<string | null>(initialDecoded?.sub ?? null);

  const login = (token: string) => {
    localStorage.setItem("access_token", token);
    const decoded = isTokenValid(token);
    setRole(decoded?.role ?? null);
    setUserId(decoded?.sub ?? null);
  };

  const logout = () => {
    localStorage.removeItem("access_token");
    setRole(null);
    setUserId(null);
  };

  return (
    <AuthContext.Provider
      value={{ isAuthenticated: role !== null, role, userId, login, logout }}
    >
      {children}
    </AuthContext.Provider>
  );
}
