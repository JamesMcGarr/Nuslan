"""OAuth provider configurations for server-side code exchange.

Each provider has its own token endpoint and client credentials.
The backend exchanges the authorization code (from mobile) for tokens,
then creates/verifies an internal session.
"""


OAUTH_PROVIDERS = {
    "google": {
        "token_endpoint": "https://oauth2.googleapis.com/token",
        "userinfo_endpoint": "https://www.googleapis.com/oauth2/v3/userinfo",
    },
    "apple": {
        "token_endpoint": "https://appleid.apple.com/auth/token",
        "userinfo_endpoint": None,  # Apple returns user info in the ID token
    },
    "facebook": {
        "token_endpoint": "https://graph.facebook.com/v19.0/oauth/access_token",
        "userinfo_endpoint": "https://graph.facebook.com/me?fields=id,name,email,picture",
    },
    "twitter": {
        "token_endpoint": "https://api.x.com/2/oauth2/token",
        "userinfo_endpoint": "https://api.x.com/2/users/me?user.fields=name,profile_image_url",
    },
}
