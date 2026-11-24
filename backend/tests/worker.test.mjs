import test from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import worker, { normalizeEmail, sanitizeDeviceInfo } from "../src/index.js";

test("normalizeEmail trims and lowercases addresses", () => {
  assert.equal(normalizeEmail("  Owner@Example.COM "), "owner@example.com");
});

test("sanitizeDeviceInfo stores only the four necessary account-support fields", () => {
  const result = sanitizeDeviceInfo({
    deviceManufacturer: " Google ",
    deviceModel: "Pixel",
    androidVersion: "16",
    appVersionName: "1.0.0",
    deviceBrand: "Google",
    deviceProduct: "Pixel",
    deviceCodeName: "oriole",
    supportedAbis: "arm64-v8a",
    sdkInt: 36,
    appVersionCode: 365,
    localeTag: "vi-VN",
    timeZoneId: "Asia/Ho_Chi_Minh",
    screenWidthPx: 1080,
    screenHeightPx: 2400,
    densityDpi: 420,
    networkType: "WIFI",
    networkStatus: "CONNECTED",
    networkValidated: true,
    unexpectedIpAddress: "192.0.2.1",
    imei: "not-allowed"
  });
  assert.deepEqual(result, {
    deviceManufacturer: "Google",
    deviceModel: "Pixel",
    androidVersion: "16",
    appVersionName: "1.0.0"
  });
});

test("sanitizeDeviceInfo bounds untrusted values", () => {
  const result = sanitizeDeviceInfo({
    deviceModel: "M".repeat(500),
    androidVersion: "A".repeat(100)
  });
  assert.equal(result.deviceModel.length, 100);
  assert.equal(result.androidVersion.length, 40);
});

test("Worker hosts updated legal pages on Cloudflare", async () => {
  const base = "https://coc-lio-auth-api.example.workers.dev";
  const terms = await worker.fetch(new Request(base + "/terms"), {});
  const privacy = await worker.fetch(new Request(base + "/privacy"), {});
  assert.equal(terms.status, 200);
  assert.equal(privacy.status, 200);
  assert.match(terms.headers.get("content-type"), /text\/html/);
  assert.match(privacy.headers.get("content-type"), /text\/html/);
  const termsHtml = await terms.text();
  const privacyHtml = await privacy.text();
  assert.match(termsHtml, /Điều khoản sử dụng/);
  assert.match(termsHtml, /Thông báo nhắc nâng cấp là thông báo cục bộ/);
  assert.doesNotMatch(termsHtml, /Firebase Cloud Messaging|FCM/);
  assert.match(privacyHtml, /Thông tin kỹ thuật thiết bị/);
  assert.match(privacyHtml, /bốn trường kỹ thuật/);
  assert.doesNotMatch(privacyHtml, /Firebase Cloud Messaging|FCM/);
  assert.match(privacyHtml, /Chủ sở hữu đã được xác thực/);
  assert.match(privacyHtml, /Cloudflare Worker\/D1/);
});

test("mirrored GPS-LIO legal pages describe WorkManager polling instead of FCM", async () => {
  const base = "https://coc-lio-auth-api.example.workers.dev";
  const terms = await worker.fetch(new Request(base + "/gps-lio/terms"), {});
  const privacy = await worker.fetch(new Request(base + "/gps-lio/privacy"), {});
  assert.equal(terms.status, 200);
  assert.equal(privacy.status, 200);

  const termsHtml = await terms.text();
  const privacyHtml = await privacy.text();
  assert.match(termsHtml, /WorkManager/);
  assert.doesNotMatch(termsHtml, /Firebase Cloud Messaging \(FCM\)|Google\/Firebase xử lý/);
  assert.match(privacyHtml, /không sử dụng Firebase Cloud Messaging/);
  assert.match(privacyHtml, /WorkManager/);
  assert.doesNotMatch(privacyHtml, /Google\/Firebase xử lý/);
});

test("Worker returns a structured OAuth configuration error when the secret is absent", async () => {
  const response = await worker.fetch(
    new Request("https://coc-lio-auth-api.example.workers.dev/api/auth/challenge", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: "{}"
    }),
    { DB: {} }
  );
  assert.equal(response.status, 503);
  const body = await response.json();
  assert.equal(body.error, "google_auth_not_configured");
});


function authenticatedDb(user) {
  const calls = [];
  const session = {
    session_id: "session-1",
    user_id: "user-1",
    expires_at: 1,
    email: user.email,
    display_name: user.display_name,
    preferred_name: user.preferred_name,
    role: user.role,
    status: "ACTIVE",
    email_verified: 1,
    required_consent_version: Number(user.required_consent_version ?? 0)
  };
  return {
    calls,
    prepare(sql) {
      return {
        bind(...params) {
          return {
            async first() {
              calls.push({ operation: "first", sql, params });
              if (sql.includes("SELECT s.id AS session_id")) return session;
              if (sql.includes("SELECT id, email, display_name")) return user;
              return null;
            },
            async run() {
              calls.push({ operation: "run", sql, params });
              return { meta: { changes: 1 } };
            }
          };
        }
      };
    }
  };
}

async function bearerToken() {
  const token = "COCLIO_TEST_SESSION_TOKEN_123456789012345678";
  const hash = createHash("sha256").update(token).digest("hex");
  return { token, hash };
}

test("admin account responses never expose legacy device fingerprint fields", async () => {
  const { token } = await bearerToken();
  const row = {
    id: "customer-1",
    email: "player@example.com",
    preferred_name: "Player",
    display_name: "Player",
    photo_url: "",
    email_verified: 1,
    role: "CUSTOMER",
    status: "ACTIVE",
    sign_in_count: 2,
    created_at: 1,
    updated_at: 2,
    last_login_at: 2,
    first_opened_at: 1,
    last_opened_at: 2,
    app_open_count: 3,
    device_info_json: JSON.stringify({
      deviceManufacturer: "Google",
      deviceModel: "Pixel",
      androidVersion: "16",
      appVersionName: "1.0.0",
      deviceBrand: "Google",
      deviceCodeName: "oriole",
      supportedAbis: "arm64-v8a",
      localeTag: "vi-VN",
      timeZoneId: "Asia/Ho_Chi_Minh",
      screenWidthPx: 1080,
      screenHeightPx: 2400,
      densityDpi: 420
    }),
    last_sign_in_details_json: "{}",
    is_online: 0
  };
  const session = {
    session_id: "session-1",
    user_id: "owner-1",
    email: "owner@example.com",
    display_name: "Owner",
    preferred_name: "Owner",
    role: "OWNER",
    status: "ACTIVE",
    email_verified: 1,
    required_consent_version: 3
  };
  const db = {
    prepare(sql) {
      return {
        bind() {
          return {
            async first() {
              return sql.includes("SELECT s.id AS session_id") ? session : null;
            },
            async run() { return { meta: { changes: 1 } }; },
            async all() { return { results: [row] }; }
          };
        }
      };
    }
  };
  const response = await worker.fetch(
    new Request("https://coc-lio-auth-api.example.workers.dev/api/admin/accounts", {
      method: "GET",
      headers: { Authorization: `Bearer ${token}` }
    }),
    { DB: db, ALLOWED_ORIGINS: "" }
  );
  assert.equal(response.status, 200);
  const account = (await response.json()).accounts[0];
  assert.equal(account.deviceManufacturer, "Google");
  assert.equal(account.deviceModel, "Pixel");
  assert.equal(account.androidVersion, "16");
  assert.equal(account.appVersionName, "1.0.0");
  for (const field of [
    "deviceBrand", "deviceProduct", "deviceCodeName", "supportedAbis",
    "sdkInt", "appVersionCode", "localeTag", "timeZoneId",
    "screenWidthPx", "screenHeightPx", "densityDpi"
  ]) {
    assert.equal(Object.hasOwn(account, field), false, `Unexpected device field: ${field}`);
  }
});

test("protected APIs reject sessions without the current data-consent version", async () => {
  const { token } = await bearerToken();
  const db = authenticatedDb({
    id: "owner-1",
    email: "owner@example.com",
    display_name: "Owner",
    preferred_name: "Owner",
    role: "OWNER",
    email_verified: 1,
    required_consent_version: 0
  });
  const response = await worker.fetch(
    new Request("https://coc-lio-auth-api.example.workers.dev/api/admin/accounts", {
      method: "GET",
      headers: { Authorization: `Bearer ${token}` }
    }),
    { DB: db, ALLOWED_ORIGINS: "" }
  );
  assert.equal(response.status, 403);
  assert.equal((await response.json()).error, "consent_required");
});

test("an unconsented session can still submit the required consent", async () => {
  const { token } = await bearerToken();
  const db = authenticatedDb({
    id: "user-1",
    email: "player@example.com",
    display_name: "Player",
    preferred_name: "Player",
    role: "CUSTOMER",
    email_verified: 1,
    required_consent_version: 0
  });
  const response = await worker.fetch(
    new Request("https://coc-lio-auth-api.example.workers.dev/api/account/consent", {
      method: "POST",
      headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" },
      body: JSON.stringify({ version: 3 })
    }),
    { DB: db, ALLOWED_ORIGINS: "" }
  );
  assert.equal(response.status, 200);
  const body = await response.json();
  assert.equal(body.saved, true);
  assert.equal(body.version, 3);
  assert.ok(Number.isSafeInteger(body.acceptedAt));
});

test("OWNER can publish an update without push notifications", async () => {
  const { token } = await bearerToken();
  const db = authenticatedDb({
    id: "owner-1",
    email: "owner@example.com",
    display_name: "Owner",
    preferred_name: "Owner",
    role: "OWNER",
    email_verified: 1,
    required_consent_version: 3
  });
  const response = await worker.fetch(
    new Request("https://coc-lio-auth-api.example.workers.dev/api/admin/app-update-policy", {
      method: "POST",
      headers: {
        Authorization: `Bearer ${token}`,
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ announcement: true, version: "2.0.0", manifest: { applicationId: "com.coc.lio", versionName: "2.0.0", tag: "v2.0.0", downloadUrl: "https://coc-lio-updates.coc-lio-huyhoahaikba.workers.dev/v1/download/v2.0.0", sha256: "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa", releaseNotes: "Test release" } })
    }),
    { DB: db, ALLOWED_ORIGINS: "" }
  );
  assert.equal(response.status, 200);
  const body = await response.json();
  assert.equal(body.updated, true);
  assert.equal(body.announcementSent, true);
  assert.equal(body.requiredVersion, "2.0.0");
  assert.ok(db.calls.some(call => call.sql.includes("INSERT INTO app_update_policy")));
});
test("authenticated presence ping refreshes session activity without requesting Android permissions", async () => {
  const { token } = await bearerToken();
  const db = authenticatedDb({
    id: "user-1",
    email: "player@example.com",
    display_name: "Player",
    preferred_name: "Player",
    role: "CUSTOMER",
    email_verified: 1,
    required_consent_version: 0
  });
  const response = await worker.fetch(
    new Request("https://coc-lio-auth-api.example.workers.dev/api/auth/ping", {
      method: "POST",
      headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" },
      body: "{}"
    }),
    { DB: db, ALLOWED_ORIGINS: "" }
  );
  assert.equal(response.status, 200);
  assert.equal((await response.json()).active, true);
  assert.ok(db.calls.some(call => call.sql.includes("UPDATE sessions SET last_seen_at = ?")));
  assert.ok(db.calls.some(call => call.sql.includes("SELECT s.id AS session_id") && !call.sql.includes("s.expires_at > ?")));
});

test("restoring an authenticated session updates last opened time and app-open count", async () => {
  const { token } = await bearerToken();
  const db = authenticatedDb({
    id: "user-1",
    email: "player@example.com",
    display_name: "Player",
    preferred_name: "Player",
    role: "CUSTOMER",
    email_verified: 1,
    required_consent_version: 0
  });
  const response = await worker.fetch(
    new Request("https://coc-lio-auth-api.example.workers.dev/api/auth/me", {
      method: "GET",
      headers: { Authorization: `Bearer ${token}` }
    }),
    { DB: db, ALLOWED_ORIGINS: "" }
  );
  assert.equal(response.status, 200);
  const body = await response.json();
  assert.equal(body.user.email, "player@example.com");
  assert.ok(db.calls.some(call =>
    call.sql.includes("UPDATE users SET last_opened_at = ?, app_open_count = app_open_count + 1")
  ));
});

