import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";

import type { AuthProvider } from "../services/authService";
import { exchangeAuthCode, signOut as authSignOut } from "../services/authService";
import { getStoredToken } from "../services/tokenStorage";
import { apiClient } from "../services/apiClient";

// ----- Types -----

interface AuthUser {
  uid: string;
  email: string;
  displayName: string;
  authProvider: AuthProvider;
  profileComplete: boolean;
}

interface AuthContextType {
  user: AuthUser | null;
  isLoading: boolean;
  isAuthenticated: boolean;
  signInWithCode: (provider: AuthProvider, code: string, codeVerifier?: string) => Promise<void>;
  signOut: () => Promise<void>;
}

// ----- Context -----

const AuthContext = createContext<AuthContextType | null>(null);

// ----- Provider -----

interface MeResponse {
  uid: string;
  email: string;
  display_name: string;
  auth_provider: string;
  profile_complete: boolean;
}

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // Check for existing session on mount
  useEffect(() => {
    async function restoreSession() {
      try {
        const token = await getStoredToken();
        if (token) {
          const me = await apiClient.get<MeResponse>("/api/v1/auth/me");
          setUser({
            uid: me.uid,
            email: me.email,
            displayName: me.display_name,
            authProvider: me.auth_provider as AuthProvider,
            profileComplete: me.profile_complete,
          });
        }
      } catch {
        // Token expired or invalid — user needs to re-authenticate
        setUser(null);
      } finally {
        setIsLoading(false);
      }
    }
    restoreSession();
  }, []);

  const signInWithCode = useCallback(
    async (provider: AuthProvider, code: string, codeVerifier?: string) => {
      setIsLoading(true);
      try {
        const result = await exchangeAuthCode(provider, code, codeVerifier);
        setUser({
          uid: result.user.uid,
          email: result.user.email,
          displayName: result.user.displayName,
          authProvider: result.user.authProvider,
          profileComplete: false,
        });
      } finally {
        setIsLoading(false);
      }
    },
    [],
  );

  const signOut = useCallback(async () => {
    await authSignOut();
    setUser(null);
  }, []);

  const value = useMemo(
    () => ({
      user,
      isLoading,
      isAuthenticated: !!user,
      signInWithCode,
      signOut,
    }),
    [user, isLoading, signInWithCode, signOut],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

// ----- Hook -----

export function useAuth(): AuthContextType {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}
