// ----- User Types -----

export interface User {
  uid: string;
  displayName: string;
  email: string;
  authProvider: AuthProvider;
  region: Region;
  createdAt: string;
  updatedAt: string;
  profileComplete: boolean;
  verified: boolean;
}

export type AuthProvider =
  | "google"
  | "facebook"
  | "apple"
  | "twitter"
  | "email";

export type Region = "eu-west-1";

// ----- Profile Types -----

export interface UserProfile {
  bio: string;
  dateOfBirth: string;
  gender: Gender;
  interestedIn: Gender[];
  interests: string[];
  photos: ProfilePhoto[];
}

export type Gender = "male" | "female" | "non-binary" | "other";

export interface ProfilePhoto {
  id: string;
  url: string;
  thumbnailUrl: string;
  order: number;
}

// ----- Chat Types -----

export interface ChatMessage {
  id: string;
  chatId: string;
  role: "user" | "assistant";
  content: string;
  createdAt: string;
}

// ----- API Types -----

export interface ApiResponse<T> {
  data: T;
  message?: string;
}

export interface ApiError {
  error: string;
  detail?: string;
  statusCode: number;
}

export interface PaginatedResponse<T> {
  data: T[];
  cursor?: string;
  hasMore: boolean;
}
