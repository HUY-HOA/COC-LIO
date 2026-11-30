# Security policy

## Reporting a vulnerability

Do not report credentials, exploit details, personal data, or unpublished vulnerability details in public Issues or Discussions.

When this repository is public and GitHub Private Vulnerability Reporting is enabled, use **Security → Report a vulnerability** and include the affected version, safe reproduction steps, and impact. GitHub's private vulnerability reporting is for public repositories; it is not a reporting channel after this repository is made private. If the repository is private, do not publish details in Issues or Discussions. Contact the maintainer through the support address on the official COC-LIO website or another established private channel. Never attach passwords, signing keys, Google OAuth Client Secrets, Google service-account files, Cloudflare API tokens, Worker secrets, or user data.

## Runtime security boundary

- Google Credential Manager is used only to authenticate the user's Google identity.
- The Android app sends a Google ID token to the Cloudflare Worker. The Worker verifies the token's signature, issuer, audience, expiry, verified email and one-time nonce.
- Cloudflare Worker enforces account authorization and issues a separate random application session. Only a hash of the session token is stored in Cloudflare D1.
- Cloudflare D1 stores account profiles, OWNER/CUSTOMER roles, account status, consent version, session metadata and the minimum audit data required by the application.
- The Cloudflare Worker serves the API and static website assets, including the terms and privacy pages. GitHub Actions deploys the Worker and applies D1 migrations.
- The Web OAuth Client ID is a public identifier and may be present in Android resources and Worker configuration. Never put a Google Client Secret, Cloudflare API token, Worker secret, private signing key or keystore password in the APK or repository.
- Village JSON, Player Tags, village names and JSON history stay on the Android device. The app does not upload village JSON to Cloudflare.

COC-LIO uses Cloudflare Worker and D1 as its application backend. It does not use Firebase Authentication, Firestore, Firebase Storage, Firebase Cloud Functions or Firebase Hosting.

## Scope and limits

- Treat the Android client as untrusted. Enforce authorization, account status, consent and session validation in the Worker, not only in the app.
- Google OAuth challenge/login endpoints are protected by per-IP Cloudflare rate limits. The limits are approximate and are not a substitute for token validation.
- Authenticated sessions expire after 90 days absolutely or 30 days without activity; the Worker enforces both limits. Users can sign in again with Google after expiry.
- Public APK update endpoints expose only release metadata and the intended APK download. Temporary diagnostic endpoints that probe GitHub credentials or buffer entire APKs are not part of the public API.
- This repository has been public. Switching it to private will restrict future access but cannot revoke clones already downloaded or public copies outside the repository. Treat any previously exposed credential as compromised; do not store production data, user exports, or operational secrets in Git.
- A security fix is not deployed until the relevant Worker version and any associated D1 migration have been deployed and verified.
