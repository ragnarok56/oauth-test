# OAuth OIDC Demo

This project demonstrates a full OIDC flow with a Django Provider, a Django Client Backend, and a React UI.

## Components

- **Provider (Port 8000):** Django app using `django-oauth-toolkit`.
- **Client (Port 8001):** Django app acting as the backend for the UI, managing sessions and tokens.
- **UI (Port 5173):** React app using Vite.

## Setup

1. **Build the images:**
   ```bash
   docker-compose build
   ```

2. **Run the setup script:**
   This runs migrations and creates the OAuth Application and test users.
   ```bash
   ./setup.sh
   ```

3. **Start the services:**
   ```bash
   docker-compose up
   ```

## Usage

1. Open `http://localhost:5173`.
2. Click **Login with Provider**.
3. You will be redirected to the Provider (Port 8000).
4. Log in with:
   - **Username:** `testuser`
   - **Password:** `testpass`
5. You will be redirected back to the UI.
6. The UI will show your user info and a **Fetch Protected Data** button.
7. The access token is set to expire in **5 minutes**.
8. When you click **Fetch Protected Data**, the Client Backend will check if the token is expired and silently refresh it using the refresh token if necessary.
9. If both tokens expire, you will be prompted to log in again.

## Features

- **Short-lived Access Tokens:** Configured to 300 seconds (5 minutes) in the Provider.
- **Silent Refresh:** The Client Backend automatically refreshes the token during API calls if it's near expiration.
- **Session Management:** User info and tokens are stored in the Django session on the Client Backend.
- **React UI Flow:** Initiates the OIDC flow, receives the authorization code, and hands it off to the backend.
