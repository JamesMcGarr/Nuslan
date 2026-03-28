import React from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";
import { StatusBar } from "expo-status-bar";

import { useAuth } from "../hooks/useAuth";

export default function HomeScreen() {
  const { user, signOut } = useAuth();

  return (
    <View style={styles.container}>
      <StatusBar style="auto" />
      <Text style={styles.greeting}>Welcome, {user?.displayName || "there"}!</Text>
      <Text style={styles.subtitle}>
        {user?.profileComplete
          ? "Your profile is ready."
          : "Let's set up your profile."}
      </Text>

      <View style={styles.infoCard}>
        <Text style={styles.infoLabel}>Email</Text>
        <Text style={styles.infoValue}>{user?.email}</Text>
        <Text style={styles.infoLabel}>Signed in with</Text>
        <Text style={styles.infoValue}>{user?.authProvider}</Text>
      </View>

      <Pressable style={styles.signOutButton} onPress={signOut}>
        <Text style={styles.signOutText}>Sign Out</Text>
      </Pressable>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#fff",
    paddingHorizontal: 24,
    paddingTop: 80,
  },
  greeting: {
    fontSize: 28,
    fontWeight: "bold",
    color: "#1a1a2e",
    marginBottom: 8,
  },
  subtitle: {
    fontSize: 16,
    color: "#666",
    marginBottom: 32,
  },
  infoCard: {
    backgroundColor: "#f8f9fa",
    borderRadius: 12,
    padding: 20,
    gap: 4,
  },
  infoLabel: {
    fontSize: 12,
    color: "#999",
    textTransform: "uppercase",
    marginTop: 12,
  },
  infoValue: {
    fontSize: 16,
    color: "#333",
  },
  signOutButton: {
    marginTop: 40,
    paddingVertical: 14,
    alignItems: "center",
    borderRadius: 12,
    borderWidth: 1,
    borderColor: "#e0e0e0",
  },
  signOutText: {
    fontSize: 16,
    color: "#e74c3c",
    fontWeight: "600",
  },
});
