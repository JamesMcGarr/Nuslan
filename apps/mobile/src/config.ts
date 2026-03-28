// Nuslan mobile app configuration
// Values are loaded from app.json extras or environment

import Constants from "expo-constants";

const ENV = {
  development: {
    apiUrl: "http://localhost:8000",
    // Firebase web client IDs — replace with your actual values from Firebase Console
    firebaseWebClientId: "YOUR_FIREBASE_WEB_CLIENT_ID.apps.googleusercontent.com",
    firebaseIosClientId: "YOUR_FIREBASE_IOS_CLIENT_ID.apps.googleusercontent.com",
    firebaseAndroidClientId: "YOUR_FIREBASE_ANDROID_CLIENT_ID.apps.googleusercontent.com",
  },
  staging: {
    apiUrl: "https://nuslan-api-staging-HASH.run.app",
    firebaseWebClientId: "",
    firebaseIosClientId: "",
    firebaseAndroidClientId: "",
  },
  production: {
    apiUrl: "https://nuslan-api-prod-HASH.run.app",
    firebaseWebClientId: "",
    firebaseIosClientId: "",
    firebaseAndroidClientId: "",
  },
};

type Environment = keyof typeof ENV;

const getEnvironment = (): Environment => {
  const channel = Constants.expoConfig?.extra?.eas?.channel;
  if (channel === "production") return "production";
  if (channel === "staging") return "staging";
  return "development";
};

export const config = ENV[getEnvironment()];
