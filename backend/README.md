# COC-LIO Cloudflare Auth API

COC-LIO backend migration target: Cloudflare Worker + D1 + Google OAuth. The Android app retains local JSON storage and does not upload village JSON to the cloud.

## Resources

- Worker: coc-lio-auth-api
- D1 database: coc_lio_auth
- D1 database ID: 124bcbff-c580-4d58-8a4b-1879bfa78b24
- COC account workers.dev subdomain: coc-lio-huyhoahaikba
- API base URL: https://coc-lio-auth-api.coc-lio-huyhoahaikba.workers.dev

## Authentication and ownership

- Android Credential Manager obtains a Google ID token for the existing Web application OAuth Client ID.
- The Worker verifies Google's RS256 signature, issuer, exact audience, expiration, verified email, and one-time nonce.
- The Worker issues random opaque bearer sessions. Only the token hash is stored in D1.
- OWNER_EMAIL is matched only after Google's token signature and verified-email claim have been validated. Configure it to the actual COC-LIO owner email after checking the legacy Firebase owner record. Do not set the owner email based only on the Cloudflare account email.
- All other Google accounts receive the CUSTOMER role.
- Admin account listing, disabling, and profile deletion are restricted to OWNER.

## Required Worker configuration

Set these as Worker secrets/variables before enabling production login:

- Secret GOOGLE_CLIENT_ID: the existing Web application OAuth Client ID currently stored as the GitHub Actions secret GOOGLE_WEB_CLIENT_ID.
- Variable OWNER_EMAIL: the COC-LIO owner email confirmed from the existing Firebase Authentication user matching the legacy owner UID T0PXzlCfddNZsWZzva2v1NCrWOf2.
- Optional variable GOOGLE_ALLOWED_AZP: comma-separated Android OAuth Client IDs if Google includes an azp claim separate from the web audience.
- D1 binding DB: coc_lio_auth.

Never put the Client Secret, Cloudflare API token, service-account JSON, or private keys in the APK or source code.

## API

- GET /health
- POST /api/auth/challenge
- POST /api/auth/google
- GET /api/auth/me
- POST /api/auth/logout
- POST /api/account/consent
- PATCH /api/account/profile
- GET /api/admin/accounts
- PATCH /api/admin/accounts/:googleSub
- DELETE /api/admin/accounts/:googleSub

## Migration and data preservation

- Existing Firestore users/{firebaseUid} documents must be exported together with Firebase Authentication providerData so the legacy Firebase UID can be mapped to the stable Google OIDC sub.
- Import existing owner and customer profiles into D1 before moving users to the new APK. Preserve the legacy UID in legacy_firebase_uid; do not use Firebase UID as the new authentication identity.
- Existing accountDisabled values must become D1 status = DISABLED.
- Required consent version/timestamp must be preserved where available. Users who have not accepted the current notice must accept it before using the app.
- Keep Firebase Authentication, Firestore, Firestore Rules and the current public website intact until D1 profile import, owner access, customer login, disable/enable, and update APK tests pass.
- The app continues to keep village JSON, Player Tag, names, history, reminders, and widget state locally on each device. No cloud-village sync is introduced by this migration.

## Deployment

From backend/, run npm run check, apply migrations/0001_identity_and_profiles.sql to the COC account's D1 database, configure the secrets/variables above, then deploy coc-lio-auth-api. Use the API base URL configured above. This repository branch is a migration candidate; Firebase has not been removed from the production APK yet.
