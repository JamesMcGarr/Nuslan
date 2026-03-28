import * as AuthSession from "expo-auth-session";
import * as WebBrowser from "expo-web-browser";
import { Platform } from "react-native";

import { config } from "../config";
import { apiClient } from "./apiClient";
import { clearTokens, storeRefreshToken, storeToken } from "./tokenStorage";

// Complete auth session for web browser redirects
WebBrowser.maybeCompleteAuthSession();

// ----- Types -----

export type AuthProvider = "google" | "apple" | "facebook" | "twitter";

interface AuthResult {
  token: string;
  refreshToken?: string;
  user: {
    uid: string;
    email: string;
    displayName: string;
    authProvider: AuthProvider;
  };
}

interface BackendAuthResponse {
  token: string;
  refresh_token?: string;
  user: {
    uid: string;
    email: string;
    display_name: string;
    auth_provider: string;
    region: string;
    profile_complete: boolean;
  };
}

// ----- Google Sign-In -----

const googleDiscovery = {
  authorizationEndpoint: "https://accounts.google.com/o/oauth2/v2/auth",
  tokenEndpoint: "https://oauth2.googleapis.com/token",
  revocationEndpoint: "https://oauth2.googleapis.com/revoke",
};

export function useGoogleAuth() {
  const clientId = Platform.select({
    ios: config.firebaseIosClientId,
    android: config.firebaseAndroidClientId,
    default: config.firebaseWebClientId,
  });

  const redirectUri = AuthSession.makeRedirectUri({
    scheme: "com.nuslan.app",
  });

  const [request, response, promptAsync] = AuthSession.useAuthRequest(
    {
      clientId: clientId || "",
      scopes: ["openid", "profile", "email"],
      redirectUri,
      responseType: AuthSession.ResponseType.Code,
      usePKCE: true,
    },
    googleDiscovery,
  );

  return { request, response, promptAsync };
}

// ----- Apple Sign-In -----

const appleDiscovery = {
  authorizationEndpoint: "https://appleid.apple.com/auth/authorize",
  tokenEndpoint: "https://appleid.apple.com/auth/token",
};

export function useAppleAuth() {
  const redirectUri = AuthSession.makeRedirectUri({
    scheme: "com.nuslan.app",
  });

  const [request, response, promptAsync] = AuthSession.useAuthRequest(
    {
      clientId: "com.nuslan.app",
      scopes: ["name", "email"],
      redirectUri,
      responseType: AuthSession.ResponseType.Code,
      usePKCE: true,
    },
    appleDiscovery,
  );

  return { request, response, promptAsync };
}

// ----- Exchange auth code with backend -----

export async function exchangeAuthCode(
  provider: AuthProvider,
  code: string,
  codeVerifier?: string,
): Promise<AuthResult> {
  const data = await apiClient.post<BackendAuthResponse>("/api/v1/auth/callback", {
    provider,
    code,
    code_verifier: codeVerifier,
    redirect_uri: AuthSession.makeRedirectUri({ scheme: "com.nuslan.app" }),
  });

  // Store tokens securely
  await storeToken(data.token);
  if (data.refresh_token) {
    await storeRefreshToken(data.refresh_token);
  }

  return {
    token: data.token,
    refreshToken: data.refresh_token,
    user: {
      uid: data.user.uid,
      email: data.user.email,
      displayName: data.user.display_name,
      authProvider: data.user.auth_provider as AuthProvider,
    },
  };
}

// ----- Sign out -----

export async function signOut(): Promise<void> {
  await clearTokens();
}
