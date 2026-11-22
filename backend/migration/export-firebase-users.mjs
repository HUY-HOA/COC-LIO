import { initializeApp, cert } from "firebase-admin/app";
import { getAuth } from "firebase-admin/auth";
import { getFirestore } from "firebase-admin/firestore";
import { mkdir, writeFile } from "node:fs/promises";
import { dirname, resolve } from "node:path";

const OWNER_FIREBASE_UID = process.env.LEGACY_OWNER_FIREBASE_UID || "T0PXzlCfddNZsWZzva2v1NCrWOf2";
const PROJECT_ID = process.env.FIREBASE_PROJECT_ID || "coc-lio-73de9";
const serviceAccountRaw = process.env.FIREBASE_SERVICE_ACCOUNT;
if (!serviceAccountRaw) throw new Error("Missing FIREBASE_SERVICE_ACCOUNT secret.");

function parseServiceAccount(raw) {
  const initial = String(raw || "").trim();
  const candidates = [
    initial,
    initial.replace(/^\\+/, ""),
    initial.replace(/^\\[nr]+/i, "").trim(),
    initial.replace(/^\\+/, "").replace(/^\\[nr]+/i, "").trim()
  ];
  for (const candidate of candidates) {
    try {
      let parsed = JSON.parse(candidate);
      if (typeof parsed === "string") parsed = JSON.parse(parsed);
      if (parsed && parsed.type === "service_account" && parsed.private_key && parsed.client_email) {
        return parsed;
      }
    } catch {
      // Try the next common copy/paste representation without logging any secret bytes.
    }
  }
  throw new Error("FIREBASE_SERVICE_ACCOUNT is not valid service-account JSON. Re-save the GitHub secret as the raw JSON file contents.");
}

const serviceAccount = parseServiceAccount(serviceAccountRaw);
const app = initializeApp({
  credential: cert(serviceAccount),
  projectId: PROJECT_ID
});
const auth = getAuth(app);
const firestore = getFirestore(app);

function timestampSeconds(value) {
  if (!value) return null;
  let millis = 0;
  if (typeof value.toMillis === "function") millis = value.toMillis();
  else if (typeof value.toDate === "function") millis = value.toDate().getTime();
  else if (typeof value === "number") millis = value;
  else if (typeof value === "string") millis = Date.parse(value);
  return Number.isFinite(millis) && millis > 0 ? Math.floor(millis / 1000) : null;
}

function safeText(value, maxLength) {
  return typeof value === "string" ? value.trim().slice(0, maxLength) : "";
}

function safeCount(value) {
  const n = Number(value);
  return Number.isSafeInteger(n) && n >= 0 ? n : 0;
}

const authUsers = new Map();
let pageToken;
do {
  const page = await auth.listUsers(1000, pageToken);
  for (const user of page.users) authUsers.set(user.uid, user);
  pageToken = page.pageToken;
} while (pageToken);

const snapshot = await firestore.collection("users").get();
const profiles = [];
const unmappedCount = [];
let ownerEmail = "";

const deviceKeys = [
  "deviceManufacturer", "deviceModel", "deviceBrand", "deviceProduct",
  "deviceCodeName", "supportedAbis", "localeTag", "timeZoneId",
  "screenWidthPx", "screenHeightPx", "densityDpi", "networkType",
  "networkStatus", "networkValidated", "androidVersion", "sdkInt",
  "appVersionName", "appVersionCode"
];

for (const document of snapshot.docs) {
  const data = document.data() || {};
  const authUser = authUsers.get(document.id);
  const googleProvider = authUser?.providerData?.find(provider => provider.providerId === "google.com");
  const googleSub = safeText(googleProvider?.uid, 200);
  if (!authUser || !googleSub || !authUser.email) {
    unmappedCount.push(document.id);
    continue;
  }

  const isLegacyOwner = document.id === OWNER_FIREBASE_UID;
  if (isLegacyOwner) ownerEmail = authUser.email.toLowerCase();

  const deviceInfo = {};
  for (const key of deviceKeys) {
    const value = data[key];
    if (typeof value === "string") deviceInfo[key] = safeText(value, 300);
    else if (typeof value === "boolean") deviceInfo[key] = value;
    else if (Number.isFinite(Number(value)) && value !== null && value !== undefined) {
      deviceInfo[key] = safeCount(value);
    }
  }

  profiles.push({
    googleSub,
    legacyFirebaseUid: document.id,
    email: authUser.email.toLowerCase(),
    emailVerified: authUser.emailVerified === true,
    displayName: safeText(data.displayName || authUser.displayName, 120),
    preferredName: safeText(data.preferredName, 40),
    photoUrl: safeText(data.photoUrl || authUser.photoURL, 2048),
    role: isLegacyOwner ? "OWNER" : "CUSTOMER",
    status: isLegacyOwner || data.accountDisabled !== true ? "ACTIVE" : "DISABLED",
    createdAt: timestampSeconds(data.createdAt) || timestampSeconds(authUser.metadata?.creationTime) || Math.floor(Date.now() / 1000),
    updatedAt: timestampSeconds(data.updatedAt) || Math.floor(Date.now() / 1000),
    lastLoginAt: timestampSeconds(data.lastSignInAt) || timestampSeconds(authUser.metadata?.lastSignInTime),
    firstOpenedAt: timestampSeconds(data.firstOpenedAt),
    lastOpenedAt: timestampSeconds(data.lastOpenedAt),
    signInCount: safeCount(data.signInCount),
    appOpenCount: safeCount(data.appOpenCount),
    requiredConsentVersion: safeCount(data.requiredAccountDataConsentVersion),
    requiredConsentAt: timestampSeconds(data.requiredAccountDataConsentAt),
    deviceInfo,
    lastSignInDetails: {}
  });
}

if (!profiles.some(profile => profile.role === "OWNER")) {
  throw new Error("Cannot map the legacy COC-LIO owner UID to a verified Google provider. Stop migration; do not promote a guessed email.");
}
if (profiles.filter(profile => profile.role === "OWNER").length !== 1) {
  throw new Error("Legacy export must contain exactly one owner profile.");
}
const duplicateSub = profiles.find((profile, index) =>
  profiles.some((other, otherIndex) => otherIndex !== index && other.googleSub === profile.googleSub)
);
if (duplicateSub) throw new Error("Duplicate Google identity found in Firebase user profiles.");

const output = {
  formatVersion: 1,
  projectId: PROJECT_ID,
  exportedAt: new Date().toISOString(),
  ownerEmail,
  profileCount: profiles.length,
  unmappedProfileCount: unmappedCount.length,
  profiles
};
const outputPath = resolve("backend/migration/firebase-users-export.json");
await mkdir(dirname(outputPath), { recursive: true });
await writeFile(outputPath, JSON.stringify(output, null, 2), { mode: 0o600 });
console.log("Exported " + profiles.length + " mapped profiles; " + unmappedCount.length + " unmapped Firestore profile(s).");
console.log("Owner profile mapping verified. No access tokens or Firebase credentials were written to the export.");
