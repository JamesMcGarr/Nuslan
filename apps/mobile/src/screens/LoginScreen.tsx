import React, { useCallback, useEffect } from "react";
import {
  ActivityIndicator,
  Platform,
  Pressable,
  StyleSheet,
  Text,
  View,
} from "react-native";

import { useAuth } from "../hooks/useAuth";
import type { AuthProvider } from "../services/authService";
import { useGoogleAuth, useAppleAuth } from "../services/authService";

const PROVIDERS: { id: AuthProvider; label: string; color: string; textColor: string; showOn?: string }[] = [
  { id: "google", label: "Continue with Google", color: "#4285F4", textColor: "#fff" },
  { id: "apple", label: "Continue with Apple", color: "#000", textColor: "#fff", showOn: "ios" },
  { id: "facebook", label: "Continue with Facebook", color: "#1877F2", textColor: "#fff" },
  { id: "twitter", label: "Continue with X", color: "#14171A", textColor: "#fff" },
];

export default function LoginScreen() {
  const { signInWithCode, isLoading } = useAuth();

  const google = useGoogleAuth();
  const apple = useAppleAuth();

  // Handle Google response
  useEffect(() => {
    if (google.response?.type === "success" && google.response.params.code) {
      signInWithCode(
        "google",
        google.response.params.code,
        google.request?.codeVerifier,
      );
    }
  }, [google.response, google.request?.codeVerifier, signInWithCode]);

  // Handle Apple response
  useEffect(() => {
    if (apple.response?.type === "success" && apple.response.params.code) {
      signInWithCode(
        "apple",
        apple.response.params.code,
        apple.request?.codeVerifier,
      );
    }
  }, [apple.response, apple.request?.codeVerifier, signInWithCode]);

  const handleProviderPress = useCallback(
    (provider: AuthProvider) => {
      switch (provider) {
        case "google":
          google.promptAsync();
          break;
        case "apple":
          apple.promptAsync();
          break;
        case "facebook":
        case "twitter":
          // TODO: Implement Facebook and Twitter OAuth flows
          console.log(`${provider} sign-in coming soon`);
          break;
      }
    },
    [google, apple],
  );

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.logo}>Nuslan</Text>
        <Text style={styles.tagline}>Find connection. Grow together.</Text>
      </View>

      <View style={styles.authButtons}>
        {PROVIDERS.filter(
          (p) => !p.showOn || p.showOn === Platform.OS,
        ).map((provider) => (
          <Pressable
            key={provider.id}
            style={[styles.authButton, { backgroundColor: provider.color }]}
            onPress={() => handleProviderPress(provider.id)}
            disabled={isLoading}
          >
            {isLoading ? (
              <ActivityIndicator color={provider.textColor} />
            ) : (
              <Text style={[styles.authButtonText, { color: provider.textColor }]}>
                {provider.label}
              </Text>
            )}
          </Pressable>
        ))}
      </View>

      <Text style={styles.terms}>
        By continuing, you agree to our Terms of Service and Privacy Policy.
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#fff",
    justifyContent: "center",
    paddingHorizontal: 32,
  },
  header: {
    alignItems: "center",
    marginBottom: 64,
  },
  logo: {
    fontSize: 48,
    fontWeight: "bold",
    color: "#1a1a2e",
    marginBottom: 8,
  },
  tagline: {
    fontSize: 18,
    color: "#666",
  },
  authButtons: {
    gap: 14,
  },
  authButton: {
    paddingVertical: 16,
    paddingHorizontal: 24,
    borderRadius: 12,
    alignItems: "center",
    justifyContent: "center",
    minHeight: 54,
  },
  authButtonText: {
    fontSize: 16,
    fontWeight: "600",
  },
  terms: {
    marginTop: 32,
    textAlign: "center",
    fontSize: 12,
    color: "#999",
    lineHeight: 18,
  },
});
