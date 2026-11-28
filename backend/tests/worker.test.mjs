import test from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import worker, { normalizeEmail, sanitizeDeviceInfo } from "../src/index.js";

test("normalizeEmail trims and lowercases addresses", () => {
  assert.equal(normalizeEmail("  Owner@Example.COM "), "owner@example.com");
});

test("sanitizeDeviceInfo keeps only the minimal account-support fields", () => {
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
  assert.equal(result.deviceManufacturer, "Google");
  assert.equal(result.deviceModel, "Pixel");
  assert.equal(result.androidVersion, "16");
  assert.equal(result.appVersionName, "1.0.0");
  assert.equal(result.deviceBrand, "Google");
  assert.equal(result.deviceCodeName, "oriole");
  assert.equal(result.supportedAbis, "arm64-v8a");
  assert.equal(result.sdkInt, 36);
  assert.equal(result.appVersionCode, 365);
  assert.equal(result.localeTag, "vi-VN");
  assert.equal(result.screenWidthPx, 1080);
  assert.equal(result.screenHeightPx, 2400);
  assert.equal(result.densityDpi, 420);
  assert.equal("networkType" in result, false);
  assert.equal("unexpectedIpAddress" in result, false);
  assert.equal("imei" in result, false);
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
  assert.match(privacyHtml, /Thông tin kỹ thuật thiết bị/);
  assert.match(privacyHtml, /Chủ sở hữu đã được xác thực/);
  assert.match(privacyHtml, /Cloudflare Worker\/D1/);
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


function authenticatedDb(user, consentVersion = 0) {
  const calls = [];
  const now = Math.floor(Date.now() / 1000);
  const session = {
    session_id: "session-1",
    user_id: "user-1",
    expires_at: now + 90 * 24 * 60 * 60,
    last_seen_at: now,
    email: user.email,
    display_name: user.display_name,
    preferred_name: user.preferred_name,
    role: user.role,
    status: "ACTIVE",
    email_verified: 1,
    required_consent_version: consentVersion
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
            async all() {
              calls.push({ operation: "all", sql, params });
              return { results: [] };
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

test("OWNER can publish an update and enqueue customer notifications", async () => {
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
  assert.equal(body.notificationsCreated, 1);
  assert.equal(body.requiredVersion, "2.0.0");
  assert.ok(db.calls.some(call => call.sql.includes("INSERT INTO app_update_policy")));
  assert.ok(db.calls.some(call => call.sql.includes("INSERT INTO notifications")));
});

test("notification inbox is scoped to the authenticated COC-LIO account", async () => {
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
    new Request("https://coc-lio-auth-api.example.workers.dev/api/notifications", {
      headers: { Authorization: `Bearer ${token}` }
    }),
    { DB: db, ALLOWED_ORIGINS: "" }
  );
  assert.equal(response.status, 200);
  assert.deepEqual((await response.json()).notifications, []);
  const query = db.calls.find(call =>
    call.operation === "all" && call.sql.includes("FROM notifications WHERE user_id = ?")
  );
  assert.ok(query);
  assert.equal(query.params[0], "user-1");
});

test("only OWNER can publish COC-LIO notifications", async () => {
  const { token } = await bearerToken();
  const db = authenticatedDb({
    id: "customer-1",
    email: "customer@example.com",
    display_name: "Customer",
    preferred_name: "Customer",
    role: "CUSTOMER",
    email_verified: 1,
    required_consent_version: 0
  });
  const response = await worker.fetch(
    new Request("https://coc-lio-auth-api.example.workers.dev/api/admin/notifications", {
      method: "POST",
      headers: {
        Authorization: `Bearer ${token}`,
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ type: "announcement", title: "Thông báo", body: "Nội dung" })
    }),
    { DB: db, ALLOWED_ORIGINS: "" }
  );
  assert.equal(response.status, 403);
  assert.equal(db.calls.some(call => call.sql.includes("INSERT INTO notifications")), false);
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
  assert.ok(db.calls.some(call => call.sql.includes("s.expires_at > ?") && call.sql.includes("s.last_seen_at > ?")));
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

test("OAuth challenge is rate limited before writing to D1", async () => {
  let databaseTouched = false;
  let observedKey = "";
  const response = await worker.fetch(
    new Request("https://coc-lio-auth-api.example.workers.dev/api/auth/challenge", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "CF-Connecting-IP": "203.0.113.10"
      },
      body: "{}"
    }),
    {
      GOOGLE_CLIENT_ID: "test-client.apps.googleusercontent.com",
      RUNTIME_ENV: "production",
      AUTH_CHALLENGE_LIMITER: {
        async limit({ key }) {
          observedKey = key;
          return { success: false };
        }
      },
      DB: {
        prepare() {
          databaseTouched = true;
          throw new Error("D1 should not be queried after a blocked request");
        }
      }
    }
  );
  assert.equal(response.status, 429);
  assert.equal(observedKey, "ip:203.0.113.10");
  assert.equal(databaseTouched, false);
});

test("Google login is rate limited before parsing or reading sign-in data", async () => {
  let observedKey = "";
  const response = await worker.fetch(
    new Request("https://coc-lio-auth-api.example.workers.dev/api/auth/google", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "CF-Connecting-IP": "203.0.113.11"
      },
      body: "{}"
    }),
    {
      GOOGLE_CLIENT_ID: "test-client.apps.googleusercontent.com",
      RUNTIME_ENV: "production",
      AUTH_LOGIN_LIMITER: {
        async limit({ key }) {
          observedKey = key;
          return { success: false };
        }
      },
      DB: {
        prepare() {
          throw new Error("D1 should not be queried after a blocked request");
        }
      }
    }
  );
  assert.equal(response.status, 429);
  assert.equal(observedKey, "ip:203.0.113.11");
});

test("production OAuth fails closed if a rate limit binding is missing", async () => {
  let databaseTouched = false;
  const response = await worker.fetch(
    new Request("https://coc-lio-auth-api.example.workers.dev/api/auth/challenge", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "CF-Connecting-IP": "203.0.113.12"
      },
      body: "{}"
    }),
    {
      GOOGLE_CLIENT_ID: "test-client.apps.googleusercontent.com",
      RUNTIME_ENV: "production",
      DB: {
        prepare() {
          databaseTouched = true;
          throw new Error("D1 should not be queried without rate limiting");
        }
      }
    }
  );
  assert.equal(response.status, 503);
  const body = await response.json();
  assert.equal(body.error, "rate_limit_not_configured");
  assert.equal(databaseTouched, false);
});


test("server tracking requires the newly updated account-data consent", async () => {
  const { token } = await bearerToken();
  const db = authenticatedDb({
    id: "player-1",
    email: "player@example.com",
    display_name: "Player",
    preferred_name: "Player",
    role: "CUSTOMER",
    email_verified: 1
  }, 3);
  const response = await worker.fetch(
    new Request("https://coc-lio-auth-api.example.workers.dev/api/coc/tracking", {
      method: "POST",
      headers: {
        Authorization: "Bearer " + token,
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ kind: "player", tag: "2PPQ", name: "Player" })
    }),
    { DB: db, ALLOWED_ORIGINS: "" }
  );
  assert.equal(response.status, 403);
  assert.equal((await response.json()).error, "account_data_consent_required");
  assert.equal(db.calls.some(call => call.sql.includes("INSERT INTO coc_tracking_targets")), false);
});

test("server tracking stores account-scoped player tags and a bounded snapshot", async () => {
  const { token } = await bearerToken();
  const db = authenticatedDb({
    id: "player-1",
    email: "player@example.com",
    display_name: "Player",
    preferred_name: "Player",
    role: "CUSTOMER",
    email_verified: 1
  }, 4);
  const response = await worker.fetch(
    new Request("https://coc-lio-auth-api.example.workers.dev/api/coc/tracking", {
      method: "POST",
      headers: {
        Authorization: "Bearer " + token,
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        kind: "player",
        tag: "#2PPQ",
        name: "Player",
        snapshot: {
          name: "Player",
          townHallLevel: 18,
          trophies: 5100,
          heroes: [{ name: "Barbarian King", level: 95, maxLevel: 100 }],
          achievements: [{ name: "Sweet Victory!", value: 1000, target: 1250 }]
        }
      })
    }),
    { DB: db, ALLOWED_ORIGINS: "" }
  );
  assert.equal(response.status, 201);
  const body = await response.json();
  assert.equal(body.saved, true);
  assert.equal(body.kind, "player");
  assert.equal(body.tag, "2PPQ");
  assert.ok(db.calls.some(call => call.sql.includes("INSERT INTO coc_tracking_targets")));
  const snapshotInsert = db.calls.find(call => call.sql.includes("INSERT OR IGNORE INTO coc_tracking_snapshots"));
  assert.ok(snapshotInsert);
  assert.equal(snapshotInsert.params[0], "player");
  assert.equal(snapshotInsert.params[1], "2PPQ");
  const snapshot = JSON.parse(snapshotInsert.params[2]);
  assert.equal(snapshot.townHallLevel, 18);
  assert.equal(snapshot.heroes[0].level, 95);
  assert.equal(snapshot.achievements[0].value, 1000);
});

test("FCM device registration is bound to the current account", async () => {
  const { token } = await bearerToken();
  const db = authenticatedDb({
    id: "player-1",
    email: "player@example.com",
    display_name: "Player",
    preferred_name: "Player",
    role: "CUSTOMER",
    email_verified: 1
  }, 4);
  const response = await worker.fetch(
    new Request("https://coc-lio-auth-api.example.workers.dev/api/push/register", {
      method: "POST",
      headers: {
        Authorization: "Bearer " + token,
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ token: "f".repeat(200) })
    }),
    { DB: db, ALLOWED_ORIGINS: "" }
  );
  assert.equal(response.status, 200);
  assert.equal((await response.json()).registered, true);
  const insert = db.calls.find(call => call.sql.includes("INSERT INTO fcm_devices"));
  assert.ok(insert);
  assert.equal(insert.params[1], "user-1");
});

test("COC lookup requires the current account-data consent", async () => {
  const { token } = await bearerToken();
  const db = authenticatedDb({
    id: "player-1",
    email: "player@example.com",
    display_name: "Player",
    preferred_name: "Player",
    role: "CUSTOMER",
    email_verified: 1
  }, 0);
  const response = await worker.fetch(
    new Request("https://coc-lio-auth-api.example.workers.dev/api/coc/lookup?type=player&tag=%232PPQ", {
      headers: { Authorization: "Bearer " + token }
    }),
    { DB: db, COC_LOOKUP_LIMITER: { limit: async () => ({ success: true }) }, COC_API_TOKEN: "test-token" }
  );
  assert.equal(response.status, 403);
  assert.equal((await response.json()).error, "account_data_consent_required");
});

test("COC lookup validates tags and fails closed when the separate API key is missing", async () => {
  const { token } = await bearerToken();
  const user = {
    id: "player-1",
    email: "player@example.com",
    display_name: "Player",
    preferred_name: "Player",
    role: "CUSTOMER",
    email_verified: 1
  };
  const invalidTag = await worker.fetch(
    new Request("https://coc-lio-auth-api.example.workers.dev/api/coc/lookup?type=player&tag=%23INVALID1", {
      headers: { Authorization: "Bearer " + token }
    }),
    { DB: authenticatedDb(user, 3), COC_LOOKUP_LIMITER: { limit: async () => ({ success: true }) }, COC_API_TOKEN: "test-token" }
  );
  assert.equal(invalidTag.status, 400);
  assert.equal((await invalidTag.json()).error, "invalid_coc_tag");

  const missingKey = await worker.fetch(
    new Request("https://coc-lio-auth-api.example.workers.dev/api/coc/lookup?type=player&tag=%232PPQ", {
      headers: { Authorization: "Bearer " + token }
    }),
    { DB: authenticatedDb(user, 3), COC_LOOKUP_LIMITER: { limit: async () => ({ success: true }) } }
  );
  assert.equal(missingKey.status, 503);
  assert.equal((await missingKey.json()).error, "coc_api_not_configured");
});

test("COC lookup has an isolated per-account rate limit", async () => {
  const { token } = await bearerToken();
  const user = {
    id: "player-1",
    email: "player@example.com",
    display_name: "Player",
    preferred_name: "Player",
    role: "CUSTOMER",
    email_verified: 1
  };
  let limiterKey = "";
  const response = await worker.fetch(
    new Request("https://coc-lio-auth-api.example.workers.dev/api/coc/lookup?type=player&tag=%232PPQ", {
      headers: { Authorization: "Bearer " + token }
    }),
    {
      DB: authenticatedDb(user, 3),
      COC_LOOKUP_LIMITER: { limit: async input => { limiterKey = input.key; return { success: false }; } },
      COC_API_TOKEN: "test-token"
    }
  );
  assert.equal(response.status, 429);
  assert.equal(limiterKey, "account:user-1");
});


test("COC lookup proxies only a validated public-data GET and keeps the API key server-side", async () => {
  const { token } = await bearerToken();
  const user = {
    id: "player-1",
    email: "player@example.com",
    display_name: "Player",
    preferred_name: "Player",
    role: "CUSTOMER",
    email_verified: 1
  };
  const originalFetch = globalThis.fetch;
  let upstreamUrl = "";
  let authorization = "";
  try {
    globalThis.fetch = async (input, init = {}) => {
      upstreamUrl = String(input);
      authorization = init.headers?.Authorization || "";
      return new Response(JSON.stringify({
        tag: "#2PPQ",
        name: "Test Player",
        townHallLevel: 19
      }), {
        status: 200,
        headers: { "Content-Type": "application/json" }
      });
    };
    const response = await worker.fetch(
      new Request("https://coc-lio-auth-api.example.workers.dev/api/coc/lookup?type=player&tag=%232PPQ", {
        headers: { Authorization: "Bearer " + token }
      }),
      {
        DB: authenticatedDb(user, 3),
        COC_LOOKUP_LIMITER: { limit: async () => ({ success: true }) },
        COC_API_TOKEN: "coc-lio-only-secret"
      }
    );
    assert.equal(response.status, 200);
    assert.match(upstreamUrl, /cocproxy\.royaleapi\.dev\/v1\/players\/%232PPQ$/);
    assert.equal(authorization, "Bearer coc-lio-only-secret");
    const body = await response.json();
    assert.equal(body.data.name, "Test Player");
    assert.equal(JSON.stringify(body).includes("coc-lio-only-secret"), false);
  } finally {
    globalThis.fetch = originalFetch;
  }
});
