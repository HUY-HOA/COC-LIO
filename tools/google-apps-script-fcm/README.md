# LIO FCM release notifier (Google Apps Script)

This is the keyless fallback for sending FCM HTTP v1 notifications when Google Cloud organization policy blocks service-account key creation.

It uses the Google account that owns the Apps Script time-driven trigger. Apps Script obtains a short-lived OAuth token with the `firebase.messaging` scope. No Service Account JSON, private key, Cloudflare secret, or billing-enabled Cloud Run service is required.

## Apps included

| App | Firebase project | FCM topic |
|---|---|---|
| COC-LIO | `coc-lio-73de9` | `coc-lio-update-notices` (published APK) and `coc-lio-announcements` (current source) |
| AUTU-LIO | `autu-lio-515207` | `autu-lio-update-notices` (published APK) and `autu-lio-announcements` (current source) |
| GPS-LIO | `gps-lio` | `gps-lio-update-notices` (published APK) and `gps-lio-announcements` (current source) |

## One-time setup

1. Open [Google Apps Script](https://script.google.com/) while signed in to the Google account that owns the Firebase projects.
2. Create a standalone project.
3. Replace the default contents of `Code.gs` with this repository's `Code.gs`.
4. In Project Settings, enable **Show "appsscript.json" manifest file**. Open `appsscript.json` and replace it with this repository's manifest.
5. In Google Cloud Console, for each Firebase project above, ensure the Firebase Cloud Messaging API is enabled.
6. Ensure the Google account running the script has the permission `cloudmessaging.messages.create` on each project. The narrow predefined role is **Firebase Cloud Messaging API Admin** (`roles/firebasecloudmessaging.admin`). A project Owner already has this permission.
7. In Apps Script, select and run `setupLioFcmReleaseNotifier` once. Accept the requested Google permissions. This stores the current release tags as a baseline and installs one 15-minute trigger. It does not send a message during setup.

The trigger runs as the Google account that created it. Keep that account's access to the Firebase projects.

For compatibility, each update/test message is sent to both the legacy topic used by the currently published APK and the announcement topic used by the current source branch. Messages include both the legacy `type=app_update` data contract and the current title/body fields.

## Test

After setup and IAM permissions are in place, optionally run `sendLioFcmTestNotifications` manually. It sends a real test push to all devices subscribed to either the legacy topic or the current announcement topic for each app. Do not run it unless you are ready to notify those devices.

## Operation

- Checks the latest non-draft, non-prerelease GitHub Release for all three repositories every 15 minutes.
- Sends a topic message only when a release tag changes.
- Updates the saved tag only after FCM returns a successful message resource name.
- Uses a script lock to prevent overlapping trigger executions.
- Logs status and errors without logging OAuth tokens.

To stop automatic checks, run `stopLioFcmReleaseNotifier`.

## Security

- Do not put service-account JSON files, private keys, OAuth tokens, or passwords in this repository.
- The Apps Script project should remain private to the owner.
- The OAuth token is short-lived and obtained at runtime using `ScriptApp.getOAuthToken()`.
- No public web app endpoint is created.
