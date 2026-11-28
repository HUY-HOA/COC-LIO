# COC-LIO server-side Clan monitoring and FCM setup

This is a separate Firebase project used only for Firebase Cloud Messaging (FCM). FCM is listed as a no-cost Firebase product and can be used on the Spark plan without adding a payment method, provided you do not enable paid Firebase/Google Cloud products. It does not enable Firebase Authentication, Firestore, Analytics, Crashlytics, Performance Monitoring, or Firebase Storage. COC-LIO account authentication, permissions, watchlists, snapshots, notification inbox, and event history remain on COC-LIO's own Cloudflare Worker and D1 resources.

## Firebase Android app setup

1. Create or select a Firebase project dedicated to COC-LIO. Add an Android app with package name \`com.coc.lio\`.
2. Enable Firebase Cloud Messaging / FCM HTTP v1 API for the project.
3. In Project settings > General, copy the Android app ID, Web API key, Project ID, and Cloud Messaging sender ID.
4. In Project settings > Service accounts, generate a private key for the service account. In Google Cloud IAM, ensure this service account has the Firebase Cloud Messaging API Admin role (`roles/firebasecloudmessaging.admin`) for the target project. Keep the JSON private; never commit it or paste it into source code.
5. Add these GitHub Actions secrets to repository \`HUY-HOA/COC-LIO\`:

| Secret | Value |
| --- | --- |
| \`COC_LIO_FCM_ANDROID_APP_ID\` | Firebase Android app ID (starts with \`1:\`) |
| \`COC_LIO_FCM_API_KEY\` | Firebase project Web API key |
| \`COC_LIO_FCM_PROJECT_ID\` | Firebase project ID |
| \`COC_LIO_FCM_SENDER_ID\` | Firebase Cloud Messaging sender ID |
| \`COC_LIO_FCM_SERVICE_ACCOUNT_JSON\` | Full service-account JSON file contents |

The Android fields are public app configuration and are embedded into the APK at release-build time. The service-account JSON is a private server credential: GitHub Actions uploads it only as Cloudflare Worker secret \`FCM_SERVICE_ACCOUNT_JSON\`. It must never appear in the APK, D1, logs, or repository files.

The existing Cloudflare deployment workflow applies D1 migrations, deploys the Worker with the one-minute Cron Trigger, and uploads the FCM secret if present. The Android FCM configuration secrets are read by the APK build workflow. A new APK must be built after all four Android configuration secrets have been added.

## Runtime behavior

- A user explicitly adds a Clan to the watchlist. The app sends only that Clan Tag and display name to COC-LIO Worker; the JSON village import/history remains on-device.
- D1 stores at most 10 Clan tags per account and one shared public-profile snapshot per unique Clan Tag across all watching accounts.
- Cloudflare Cron runs once per minute. It processes up to 5 unique due Clan tags per invocation, fetches the public Clan profile through the COC-LIO API credential, compares the projection with the previous snapshot, writes a change event and a per-account inbox notification, then queues FCM sends.
- Snapshot comparison includes Clan profile fields and public member list data (member Player Tag, name, role, and Town Hall level). It can identify joins, departures, and Town Hall level changes if the upstream API exposes them.
- FCM sends data-only high-priority Android messages. The Android messaging service displays a local notification. The D1 inbox remains the fallback and is synced by WorkManager.
- A user removing a Clan from the watchlist stops monitoring for that account. The shared snapshot is deleted once no account follows that Clan. Change-event history is retained for 30 days.
- If the upstream API returns rate limits/errors, the monitor backs off and retries later. More than five unique watched Clans are queued across successive Cron cycles; monitoring interval per Clan therefore depends on the total active watchlist size.

## Limits and accuracy

"Every minute" is the scheduler interval, not a guarantee that the upstream game data is refreshed every second. API caching/propagation, request latency, rate limits, Cron propagation, Cloudflare quotas, FCM delivery, Android notification permission, connectivity, OEM battery policies, and force-stop can all add delay. A stopped/disabled device notification channel will prevent visible alerts. FCM does not make the game API itself real-time.

The current Free Worker plan has finite daily request, CPU, and subrequest quotas. Monitoring uses a bounded batch and backs off on upstream failures. If the active watchlist becomes large or the worker reaches plan limits, increase the plan/worker limits or lower the polling batch; do not create parallel polling loops per user.

## Privacy

Server-side monitoring stores the Clan Tag, public Clan profile snapshot, and public member data needed for comparison. FCM registration tokens are stored in D1 against the signed-in COC-LIO account to route push messages. The user must explicitly accept the separate Clan-monitoring consent before using watchlist, server-monitoring, or FCM-token registration endpoints. Existing general account/API consent remains unchanged. A user sees a separate opt-in the first time they enable Clan monitoring; the app does not register an FCM token before this opt-in. Legacy Clan entries that existed only on the device are not uploaded automatically. To migrate one, open that Clan's profile and explicitly choose “Bật theo dõi máy chủ” after accepting the separate opt-in. The tracking endpoint returns a clear service-not-configured error until the FCM service-account secret is deployed; users cannot activate monitoring without push delivery being ready. The service-account private key remains a Cloudflare Worker secret.
