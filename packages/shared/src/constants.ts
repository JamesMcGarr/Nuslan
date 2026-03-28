// API version prefix
export const API_VERSION = "v1";
export const API_BASE_PATH = `/api/${API_VERSION}`;

// Regions
export const REGIONS = {
  "eu-west-1": {
    name: "Ireland",
    firestoreLocation: "europe-west1",
    timezone: "Europe/Dublin",
  },
} as const;

export const DEFAULT_REGION: keyof typeof REGIONS = "eu-west-1";

// Limits
export const MAX_BIO_LENGTH = 500;
export const MAX_PHOTOS = 6;
export const MAX_INTERESTS = 20;
export const MAX_CHAT_MESSAGES_PER_HOUR = 60;

// Crisis helplines (region-aware)
export const CRISIS_HELPLINES = {
  "eu-west-1": [
    { name: "Samaritans", phone: "116 123", available: "24/7" },
    { name: "Pieta House", phone: "1800 247 247", available: "24/7" },
    { name: "Crisis Text Line", sms: "Text HELLO to 51444", available: "24/7" },
  ],
} as const;
