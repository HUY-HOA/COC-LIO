# Security policy

## Reporting a vulnerability

Do not report credentials, exploit details, personal data, or unpublished vulnerability details in public Issues or Discussions.

Use GitHub's private vulnerability reporting for this repository:
1. Open the repository's Security tab.
2. Select Report a vulnerability.
3. Include the affected version, reproduction steps, impact, and a safe proof of concept.

If private vulnerability reporting is unavailable, contact the maintainer through the support address on the official COC-LIO website. Never attach passwords, signing keys, Google OAuth Client Secrets, Google service-account files, Cloudflare API tokens, Worker secrets, or user data.

## Runtime security boundary

- Google Credential Manager is used only to authenticate the user's Google identity.
- The Android app sends a Google ID token to the Cloudflare Worker. The Worker verifies the token's signature, issuer, audience, expiry, verified email and one-time nonce.
- Cloudflare Worker enforces account authorization and issues a separate random application session. Only a hash of the session token is stored in Cloudflare D1.
- Cloudflare D1 stores account profiles, OWNER/CUSTOMER roles, account status, consent version, session metadata and the minimum audit data required by the application.
- The Cloudflare Worker serves the API and static website assets, including the terms and privacy pages. GitHub Actions deploys the Worker and applies D1 migrations.
- The Web OAuth Client ID is a public identifier and may be present in Android resources and Worker configuration. Never put a Google Client Secret, Cloudflare API token, Worker secret, Firebase service-account JSON/private key, private signing key or keystore password in the APK or repository.
- Village JSON, village names and JSON history stay on the Android device. Player/Clan Tags and a whitelist snapshot of public fields are sent to Cloudflare D1 only when a user explicitly opts into server monitoring. FCM device registration tokens are stored against the authenticated account to route push notifications.

COC-LIO uses Cloudflare Worker and D1 as its application backend. Firebase Cloud Messaging is used only as the Android push transport. Firebase Authentication, Firestore, Storage, Cloud Functions, Analytics, Crashlytics and Firebase Hosting are not used.

## FCM security boundary

- The Android build contains only Firebase client configuration values (project ID, application ID, API key and sender ID); these are client identifiers/configuration, not service-account credentials.
- The Firebase service-account JSON is stored only as GitHub Secret `COC_LIO_FCM_SERVICE_ACCOUNT_JSON` and Cloudflare Worker Secret `FCM_SERVICE_ACCOUNT_JSON`. Restrict it to the COC-LIO Firebase project and rotate/revoke it if exposed.
- FCM registration tokens are account-bound, stored in D1 and removed from the account on app sign-out when the app can contact the Worker. FCM tokens must not be written to logs, source code or public issue reports.
- Push is data-only; Android service displays notifications locally. D1 remains the fallback inbox if FCM delivery fails.

## Scope and limits

- Treat the Android client as untrusted. Enforce authorization, account status, consent and session validation in the Worker, not only in the app.
- Google OAuth challenge/login endpoints are protected by per-IP Cloudflare rate limits. The limits are approximate and are not a substitute for token validation.
- Authenticated sessions expire after 90 days absolutely or 30 days without activity; the Worker enforces both limits. Users can sign in again with Google after expiry.
- Public APK update endpoints expose only release metadata and the intended APK download. Temporary diagnostic endpoints that probe GitHub credentials or buffer entire APKs are not part of the public API.
- Public source code and Git history can be copied. Do not store confidential source, production data, user exports or operational secrets in this public repository.
- A security fix is not deployed until the relevant Worker version and any associated D1 migration have been deployed and verified.
