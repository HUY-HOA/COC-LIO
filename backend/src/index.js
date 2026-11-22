const encoder = new TextEncoder();
const REQUIRED_CONSENT_VERSION = 2;

class HttpError extends Error {
  constructor(status, code, message) {
    super(message);
    this.status = status;
    this.code = code;
  }
}

function jsonResponse(request, body, status, env) {
  const origin = request.headers.get("Origin");
  const allowed = String(env.ALLOWED_ORIGINS || "")
    .split(",").map(value => value.trim()).filter(Boolean);
  const headers = {
    "Content-Type": "application/json; charset=utf-8",
    "Cache-Control": "no-store",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
    "Strict-Transport-Security": "max-age=31536000",
    "Vary": "Origin"
  };
  if (origin && allowed.includes(origin)) {
    headers["Access-Control-Allow-Origin"] = origin;
    headers["Access-Control-Allow-Headers"] = "Authorization, Content-Type";
    headers["Access-Control-Allow-Methods"] = "GET, POST, PATCH, DELETE, OPTIONS";
    headers["Access-Control-Max-Age"] = "600";
  }
  return new Response(JSON.stringify(body), { status, headers });
}

function validateOrigin(request, env) {
  const origin = request.headers.get("Origin");
  if (!origin) return;
  const allowed = String(env.ALLOWED_ORIGINS || "")
    .split(",").map(value => value.trim()).filter(Boolean);
  if (!allowed.includes(origin)) {
    throw new HttpError(403, "origin_not_allowed", "Nguồn truy cập không được phép.");
  }
}

function parseJson(value) {
  try {
    return JSON.parse(value);
  } catch {
    throw new HttpError(400, "invalid_json", "Dữ liệu JSON không hợp lệ.");
  }
}

async function readBody(request, maxChars = 24000) {
  const text = await request.text();
  if (text.length > maxChars) throw new HttpError(413, "body_too_large", "Dữ liệu gửi lên quá lớn.");
  return text ? parseJson(text) : {};
}

function base64UrlEncode(bytes) {
  let binary = "";
  for (const byte of bytes) binary += String.fromCharCode(byte);
  return btoa(binary).replace(/=/g, "").replace(/\+/g, "-").replace(/\//g, "_");
}

function base64UrlDecode(value) {
  const normalized = value.replace(/-/g, "+").replace(/_/g, "/");
  const padded = normalized + "=".repeat((4 - normalized.length % 4) % 4);
  const binary = atob(padded);
  return Uint8Array.from(binary, character => character.charCodeAt(0));
}

function randomToken(size = 48) {
  const bytes = new Uint8Array(size);
  crypto.getRandomValues(bytes);
  return base64UrlEncode(bytes);
}

async function sha256(value) {
  const digest = await crypto.subtle.digest("SHA-256", encoder.encode(value));
  return Array.from(new Uint8Array(digest), byte => byte.toString(16).padStart(2, "0")).join("");
}

export function normalizeEmail(value) {
  return String(value || "").trim().toLowerCase();
}

function textField(value, maxLength) {
  return typeof value === "string" ? value.trim().slice(0, maxLength) : "";
}

function integerField(value, maxValue) {
  const number = Number(value);
  return Number.isSafeInteger(number) && number >= 0 && number <= maxValue ? number : 0;
}

export function sanitizeDeviceInfo(value) {
  if (!value || typeof value !== "object" || Array.isArray(value)) return {};
  const networkTypes = new Set(["NONE", "VPN", "WIFI", "CELLULAR", "ETHERNET", "OTHER"]);
  const networkStates = new Set(["CONNECTED", "OFFLINE"]);
  const networkType = textField(value.networkType, 20);
  const networkStatus = textField(value.networkStatus, 20);
  return {
    deviceManufacturer: textField(value.deviceManufacturer, 80),
    deviceModel: textField(value.deviceModel, 100),
    deviceBrand: textField(value.deviceBrand, 80),
    deviceProduct: textField(value.deviceProduct, 100),
    deviceCodeName: textField(value.deviceCodeName, 100),
    supportedAbis: textField(value.supportedAbis, 300),
    localeTag: textField(value.localeTag, 40),
    timeZoneId: textField(value.timeZoneId, 80),
    screenWidthPx: integerField(value.screenWidthPx, 20000),
    screenHeightPx: integerField(value.screenHeightPx, 20000),
    densityDpi: integerField(value.densityDpi, 2000),
    networkType: networkTypes.has(networkType) ? networkType : "OTHER",
    networkStatus: networkStates.has(networkStatus) ? networkStatus : "OFFLINE",
    networkValidated: value.networkValidated === true,
    androidVersion: textField(value.androidVersion, 40),
    sdkInt: integerField(value.sdkInt, 1000),
    appVersionName: textField(value.appVersionName, 40),
    appVersionCode: integerField(value.appVersionCode, 2147483647)
  };
}

async function verifyGoogleIdToken(idToken, expectedNonce, env) {
  if (!env.GOOGLE_CLIENT_ID) {
    throw new HttpError(503, "google_auth_not_configured", "Google OAuth chưa được cấu hình trên máy chủ.");
  }
  if (typeof idToken !== "string" || idToken.length > 16000) {
    throw new HttpError(400, "invalid_id_token", "Thiếu Google ID token hợp lệ.");
  }

  const parts = idToken.split(".");
  if (parts.length !== 3) throw new HttpError(401, "invalid_id_token", "Google ID token không hợp lệ.");
  let header;
  let claims;
  try {
    header = JSON.parse(new TextDecoder().decode(base64UrlDecode(parts[0])));
    claims = JSON.parse(new TextDecoder().decode(base64UrlDecode(parts[1])));
  } catch {
    throw new HttpError(401, "invalid_id_token", "Không đọc được Google ID token.");
  }
  if (header.alg !== "RS256" || typeof header.kid !== "string") {
    throw new HttpError(401, "invalid_id_token", "Chữ ký Google ID token không được hỗ trợ.");
  }

  const keyResponse = await fetch("https://www.googleapis.com/oauth2/v3/certs", {
    headers: { Accept: "application/json" },
    cf: { cacheTtl: 300, cacheEverything: true }
  });
  if (!keyResponse.ok) throw new HttpError(503, "google_keys_unavailable", "Không thể xác minh khóa ký của Google lúc này.");
  const keySet = await keyResponse.json();
  const jwk = (keySet.keys || []).find(key => key.kid === header.kid && key.kty === "RSA" && key.use === "sig");
  if (!jwk) throw new HttpError(401, "unknown_signing_key", "Không nhận diện được khóa ký Google.");

  const publicKey = await crypto.subtle.importKey(
    "jwk", jwk,
    { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" },
    false, ["verify"]
  );
  const validSignature = await crypto.subtle.verify(
    { name: "RSASSA-PKCS1-v1_5" },
    publicKey,
    base64UrlDecode(parts[2]),
    encoder.encode(parts[0] + "." + parts[1])
  );
  if (!validSignature) throw new HttpError(401, "invalid_signature", "Chữ ký Google ID token không hợp lệ.");

  const now = Math.floor(Date.now() / 1000);
  const audiences = Array.isArray(claims.aud) ? claims.aud : [claims.aud];
  const issuerValid = claims.iss === "https://accounts.google.com" || claims.iss === "accounts.google.com";
  if (!issuerValid || !audiences.includes(env.GOOGLE_CLIENT_ID)) {
    throw new HttpError(401, "invalid_token_audience", "Google ID token không thuộc OAuth Client của COC-LIO.");
  }
  if (claims.azp) {
    const allowedParties = new Set([
      env.GOOGLE_CLIENT_ID,
      ...String(env.GOOGLE_ALLOWED_AZP || "").split(",").map(value => value.trim()).filter(Boolean)
    ]);
    if (!allowedParties.has(claims.azp)) {
      throw new HttpError(401, "invalid_authorized_party", "Nguồn gửi Google ID token không hợp lệ.");
    }
  }
  if (!Number.isFinite(claims.exp) || claims.exp <= now ||
      !Number.isFinite(claims.iat) || claims.iat > now + 60) {
    throw new HttpError(401, "expired_id_token", "Google ID token đã hết hạn.");
  }
  if (!expectedNonce || claims.nonce !== expectedNonce) {
    throw new HttpError(401, "nonce_mismatch", "Mã xác thực đăng nhập không khớp.");
  }
  if (typeof claims.sub !== "string" || !claims.sub ||
      typeof claims.email !== "string" ||
      !(claims.email_verified === true || claims.email_verified === "true")) {
    throw new HttpError(401, "unverified_google_account", "Tài khoản Google phải có email đã xác minh.");
  }

  const optional = (key, maxLength) =>
    typeof claims[key] === "string" ? claims[key].trim().slice(0, maxLength) || null : null;
  const httpsUrl = key => {
    const value = optional(key, 2048);
    if (!value) return null;
    try {
      const url = new URL(value);
      return url.protocol === "https:" ? url.toString() : null;
    } catch {
      return null;
    }
  };
  return {
    sub: claims.sub,
    email: normalizeEmail(claims.email),
    emailVerified: true,
    displayName: optional("name", 120),
    givenName: optional("given_name", 120),
    familyName: optional("family_name", 120),
    photoUrl: httpsUrl("picture")
  };
}

async function requireSession(request, env) {
  const authorization = request.headers.get("Authorization") || "";
  const match = authorization.match(/^Bearer ([A-Za-z0-9_-]{40,100})$/);
  if (!match) throw new HttpError(401, "authentication_required", "Vui lòng đăng nhập Google.");
  const tokenHash = await sha256(match[1]);
  const now = Math.floor(Date.now() / 1000);
  const session = await env.DB.prepare(
    "SELECT s.id AS session_id, s.user_id, s.expires_at, u.email, u.display_name, u.preferred_name, " +
    "u.role, u.status, u.email_verified, u.required_consent_version " +
    "FROM sessions s JOIN users u ON u.id = s.user_id " +
    "WHERE s.token_hash = ? AND s.revoked_at IS NULL AND s.expires_at > ?"
  ).bind(tokenHash, now).first();
  if (!session || session.status !== "ACTIVE" || session.email_verified !== 1) {
    throw new HttpError(401, "invalid_session", "Phiên đăng nhập đã hết hạn hoặc tài khoản đã bị khóa.");
  }
  await env.DB.prepare("UPDATE sessions SET last_seen_at = ? WHERE id = ?")
    .bind(now, session.session_id).run();
  return session;
}

function requireOwner(session) {
  if (session.role !== "OWNER") {
    throw new HttpError(403, "insufficient_permissions", "Chỉ chủ sở hữu COC-LIO được thực hiện thao tác này.");
  }
}

function publicUser(user) {
  return {
    id: user.id,
    email: user.email,
    displayName: user.display_name || "",
    preferredName: user.preferred_name || "",
    role: user.role,
    emailVerified: user.email_verified === 1,
    requiredAccountDataConsentVersion: Number(user.required_consent_version || 0)
  };
}

async function createChallenge(request, env) {
  if (!env.GOOGLE_CLIENT_ID) {
    throw new HttpError(503, "google_auth_not_configured", "Google OAuth chưa được cấu hình trên máy chủ.");
  }
  const id = crypto.randomUUID();
  const nonce = randomToken(32);
  const now = Math.floor(Date.now() / 1000);
  await env.DB.prepare(
    "INSERT INTO auth_challenges (id, nonce_hash, expires_at, created_at) VALUES (?, ?, ?, ?)"
  ).bind(id, await sha256(nonce), now + 300, now).run();
  await env.DB.prepare("DELETE FROM auth_challenges WHERE expires_at < ? OR consumed_at IS NOT NULL")
    .bind(now - 300).run();
  return { challengeId: id, nonce, expiresInSeconds: 300 };
}

async function googleLogin(request, env) {
  const body = await readBody(request);
  if (typeof body.challengeId !== "string" || typeof body.idToken !== "string") {
    throw new HttpError(400, "missing_sign_in_fields", "Thiếu thông tin đăng nhập Google.");
  }
  const now = Math.floor(Date.now() / 1000);
  const challenge = await env.DB.prepare(
    "SELECT id, nonce_hash, expires_at, consumed_at FROM auth_challenges WHERE id = ?"
  ).bind(body.challengeId).first();
  if (!challenge || challenge.consumed_at || challenge.expires_at <= now) {
    throw new HttpError(401, "invalid_challenge", "Yêu cầu đăng nhập đã hết hạn. Hãy thử lại.");
  }
  const nonce = typeof body.nonce === "string" ? body.nonce : "";
  if (!nonce || await sha256(nonce) !== challenge.nonce_hash) {
    throw new HttpError(401, "invalid_challenge_nonce", "Mã xác thực đăng nhập không hợp lệ.");
  }
  const identity = await verifyGoogleIdToken(body.idToken, nonce, env);
  const consumed = await env.DB.prepare(
    "UPDATE auth_challenges SET consumed_at = ? WHERE id = ? AND nonce_hash = ? AND consumed_at IS NULL AND expires_at > ?"
  ).bind(now, challenge.id, challenge.nonce_hash, now).run();
  if (consumed.meta?.changes !== 1) {
    throw new HttpError(409, "challenge_already_used", "Yêu cầu đăng nhập này đã được sử dụng.");
  }

  const ownerEmail = normalizeEmail(env.OWNER_EMAIL);
  const ownerCandidate = ownerEmail && identity.email === ownerEmail;
  let user = await env.DB.prepare(
    "SELECT id, email, display_name, preferred_name, role, status, email_verified, sign_in_count, app_open_count " +
    "FROM users WHERE google_sub = ?"
  ).bind(identity.sub).first();

  if (!user) {
    const conflict = await env.DB.prepare("SELECT id FROM users WHERE lower(email) = ?")
      .bind(identity.email).first();
    if (conflict) throw new HttpError(409, "google_identity_conflict", "Email này đã liên kết với một Google ID khác.");
    const existingOwner = ownerCandidate
      ? await env.DB.prepare("SELECT id FROM users WHERE role = 'OWNER' LIMIT 1").first()
      : null;
    if (ownerCandidate && existingOwner) {
      throw new HttpError(409, "owner_already_configured", "Tài khoản chủ sở hữu đã được cấu hình trước đó.");
    }
    const role = ownerCandidate ? "OWNER" : "CUSTOMER";
    await env.DB.prepare(
      "INSERT INTO users (id, google_sub, email, email_verified, display_name, role, status, created_at, updated_at, " +
      "last_login_at, first_opened_at, last_opened_at, sign_in_count, app_open_count, photo_url) " +
      "VALUES (?, ?, ?, 1, ?, ?, 'ACTIVE', ?, ?, ?, ?, ?, 1, 1, ?)"
    ).bind(identity.sub, identity.sub, identity.email, identity.displayName, role, now, now, now, now, now, identity.photoUrl).run();
    user = {
      id: identity.sub, email: identity.email, display_name: identity.displayName,
      preferred_name: "", role, status: "ACTIVE", email_verified: 1,
      sign_in_count: 1, app_open_count: 1
    };
  } else {
    if (user.status !== "ACTIVE") {
      throw new HttpError(403, "account_disabled", "Tài khoản COC-LIO đã bị chủ sở hữu vô hiệu hóa. Vui lòng liên hệ nhà phát triển.");
    }
    if (ownerCandidate && user.role !== "OWNER") {
      const existingOwner = await env.DB.prepare("SELECT id FROM users WHERE role = 'OWNER' LIMIT 1").first();
      if (existingOwner && existingOwner.id !== user.id) {
        throw new HttpError(409, "owner_identity_conflict", "Đã tồn tại một tài khoản chủ sở hữu khác.");
      }
      await env.DB.prepare("UPDATE users SET role = 'OWNER' WHERE id = ?").bind(user.id).run();
      user.role = "OWNER";
    }
    await env.DB.prepare(
      "UPDATE users SET email = ?, email_verified = 1, display_name = ?, photo_url = ?, " +
      "updated_at = ?, last_login_at = ?, last_opened_at = ?, sign_in_count = sign_in_count + 1, " +
      "app_open_count = app_open_count + 1 WHERE id = ?"
    ).bind(identity.email, identity.displayName, identity.photoUrl, now, now, now, user.id).run();
  }

  const deviceInfo = sanitizeDeviceInfo(body.deviceInfo);
  const deviceLabel = textField(body.deviceLabel, 100);
  await env.DB.prepare(
    "UPDATE users SET device_info_json = ?, last_sign_in_details_json = ? WHERE id = ?"
  ).bind(
    JSON.stringify(deviceInfo),
    JSON.stringify({ deviceLabel, signedInAt: now }),
    user.id
  ).run();

  const rawToken = randomToken(48);
  const sessionId = crypto.randomUUID();
  const ttl = Math.min(2592000, Math.max(300, Number(env.SESSION_TTL_SECONDS || 2592000)));
  const expiresAt = now + ttl;
  await env.DB.prepare(
    "INSERT INTO sessions (id, user_id, token_hash, created_at, expires_at, last_seen_at, device_label) VALUES (?, ?, ?, ?, ?, ?, ?)"
  ).bind(sessionId, user.id, await sha256(rawToken), now, expiresAt, now, deviceLabel).run();

  const fresh = await env.DB.prepare(
    "SELECT id, email, display_name, preferred_name, role, email_verified, required_consent_version FROM users WHERE id = ?"
  ).bind(user.id).first();
  return {
    accessToken: rawToken,
    tokenType: "Bearer",
    expiresAt,
    user: publicUser(fresh)
  };
}

async function getMe(request, env, session) {
  const user = await env.DB.prepare(
    "SELECT id, email, display_name, preferred_name, role, email_verified, required_consent_version " +
    "FROM users WHERE id = ?"
  ).bind(session.user_id).first();
  return { user: publicUser(user) };
}

async function saveConsent(request, env, session) {
  const body = await readBody(request, 4000);
  const version = Number(body.version);
  if (version !== REQUIRED_CONSENT_VERSION) {
    throw new HttpError(400, "invalid_consent_version", "Phiên bản xác nhận dữ liệu không hợp lệ.");
  }
  const now = Math.floor(Date.now() / 1000);
  await env.DB.prepare(
    "UPDATE users SET required_consent_version = ?, required_consent_at = ?, updated_at = ? WHERE id = ?"
  ).bind(version, now, now, session.user_id).run();
  return { saved: true, version, acceptedAt: now };
}

async function savePreferredName(request, env, session) {
  const body = await readBody(request, 4000);
  const name = textField(body.preferredName, 40);
  if (!name) throw new HttpError(400, "invalid_preferred_name", "Tên hiển thị phải có từ 1 đến 40 ký tự.");
  const now = Math.floor(Date.now() / 1000);
  await env.DB.prepare(
    "UPDATE users SET preferred_name = ?, updated_at = ? WHERE id = ?"
  ).bind(name, now, session.user_id).run();
  return { saved: true, preferredName: name };
}

function mapAdminAccount(row) {
  let device = {};
  let signIn = {};
  try { device = JSON.parse(row.device_info_json || "{}"); } catch {}
  try { signIn = JSON.parse(row.last_sign_in_details_json || "{}"); } catch {}
  return {
    uid: row.id,
    email: row.email,
    preferredName: row.preferred_name || "",
    displayName: row.display_name || "",
    givenName: "",
    familyName: "",
    photoUrl: row.photo_url || "",
    emailVerified: row.email_verified === 1,
    providerId: "google.com",
    signInCount: Number(row.sign_in_count || 0),
    createdAt: Number(row.created_at || 0) * 1000,
    lastSignInAt: Number(row.last_login_at || 0) * 1000,
    updatedAt: Number(row.updated_at || 0) * 1000,
    isAdmin: row.role === "OWNER",
    isOnline: false,
    firstOpenedAt: Number(row.first_opened_at || 0) * 1000,
    lastOpenedAt: Number(row.last_opened_at || 0) * 1000,
    appOpenCount: Number(row.app_open_count || 0),
    deviceManufacturer: device.deviceManufacturer || "",
    deviceModel: device.deviceModel || "",
    deviceBrand: device.deviceBrand || "",
    deviceProduct: device.deviceProduct || "",
    deviceCodeName: device.deviceCodeName || "",
    supportedAbis: device.supportedAbis || "",
    localeTag: device.localeTag || "",
    timeZoneId: device.timeZoneId || "",
    screenWidthPx: Number(device.screenWidthPx || 0),
    screenHeightPx: Number(device.screenHeightPx || 0),
    densityDpi: Number(device.densityDpi || 0),
    networkType: device.networkType || "",
    networkStatus: device.networkStatus || "",
    networkValidated: device.networkValidated === true,
    androidVersion: device.androidVersion || "",
    sdkInt: Number(device.sdkInt || 0),
    appVersionName: device.appVersionName || "",
    appVersionCode: Number(device.appVersionCode || 0),
    accountDisabled: row.status !== "ACTIVE",
    signedInAt: Number(signIn.signedInAt || 0) * 1000,
    deviceLabel: signIn.deviceLabel || ""
  };
}

async function listAdminAccounts(request, env, session) {
  requireOwner(session);
  const result = await env.DB.prepare(
    "SELECT id, email, preferred_name, display_name, photo_url, email_verified, role, status, " +
    "sign_in_count, created_at, updated_at, last_login_at, first_opened_at, last_opened_at, app_open_count, " +
    "device_info_json, last_sign_in_details_json FROM users ORDER BY role DESC, last_login_at DESC"
  ).all();
  return { accounts: (result.results || []).map(mapAdminAccount) };
}

async function updateAdminAccount(request, env, session, userId) {
  requireOwner(session);
  if (!userId || userId === session.user_id) {
    throw new HttpError(400, "invalid_target_account", "Không thể thay đổi trạng thái tài khoản chủ sở hữu đang đăng nhập.");
  }
  const body = await readBody(request, 4000);
  const disabled = body.accountDisabled === true;
  const exists = await env.DB.prepare("SELECT id FROM users WHERE id = ?").bind(userId).first();
  if (!exists) throw new HttpError(404, "account_not_found", "Không tìm thấy hồ sơ tài khoản.");
  const now = Math.floor(Date.now() / 1000);
  await env.DB.prepare("UPDATE users SET status = ?, updated_at = ? WHERE id = ?")
    .bind(disabled ? "DISABLED" : "ACTIVE", now, userId).run();
  if (disabled) {
    await env.DB.prepare("UPDATE sessions SET revoked_at = ? WHERE user_id = ? AND revoked_at IS NULL")
      .bind(now, userId).run();
  }
  return { updated: true, accountDisabled: disabled };
}

async function deleteAdminAccount(request, env, session, userId) {
  requireOwner(session);
  if (!userId || userId === session.user_id) {
    throw new HttpError(400, "invalid_target_account", "Không thể xóa hồ sơ chủ sở hữu đang đăng nhập.");
  }
  const existing = await env.DB.prepare("SELECT id FROM users WHERE id = ?").bind(userId).first();
  if (!existing) throw new HttpError(404, "account_not_found", "Không tìm thấy hồ sơ tài khoản.");
  await env.DB.prepare("DELETE FROM sessions WHERE user_id = ?").bind(userId).run();
  await env.DB.prepare("DELETE FROM users WHERE id = ?").bind(userId).run();
  return { deleted: true, userId };
}

async function logout(request, env, session) {
  await env.DB.prepare("UPDATE sessions SET revoked_at = ? WHERE id = ?")
    .bind(Math.floor(Date.now() / 1000), session.session_id).run();
  return { signedOut: true };
}

export default {
  async fetch(request, env) {
    try {
      validateOrigin(request, env);
      if (request.method === "OPTIONS") return jsonResponse(request, {}, 204, env);
      const url = new URL(request.url);
      const path = url.pathname.replace(/\/+$/, "") || "/";
      if (path === "/health" && request.method === "GET") {
        return jsonResponse(request, {
          ok: true,
          service: "coc-lio-auth-api",
          googleAuthConfigured: Boolean(env.GOOGLE_CLIENT_ID),
          databaseConfigured: Boolean(env.DB)
        }, 200, env);
      }
      if (path === "/api/auth/challenge" && request.method === "POST") {
        return jsonResponse(request, await createChallenge(request, env), 200, env);
      }
      if (path === "/api/auth/google" && request.method === "POST") {
        return jsonResponse(request, await googleLogin(request, env), 200, env);
      }
      if (path === "/api/auth/me" && request.method === "GET") {
        const session = await requireSession(request, env);
        return jsonResponse(request, await getMe(request, env, session), 200, env);
      }
      if (path === "/api/auth/logout" && request.method === "POST") {
        const session = await requireSession(request, env);
        return jsonResponse(request, await logout(request, env, session), 200, env);
      }
      if (path === "/api/account/consent" && request.method === "POST") {
        const session = await requireSession(request, env);
        return jsonResponse(request, await saveConsent(request, env, session), 200, env);
      }
      if (path === "/api/account/profile" && (request.method === "POST" || request.method === "PATCH")) {
        const session = await requireSession(request, env);
        return jsonResponse(request, await savePreferredName(request, env, session), 200, env);
      }
      if (path === "/api/admin/accounts" && request.method === "GET") {
        const session = await requireSession(request, env);
        return jsonResponse(request, await listAdminAccounts(request, env, session), 200, env);
      }
      const adminStatusMatch = path.match(/^\/api\/admin\/accounts\/([^/]+)\/status$/);
      if (adminStatusMatch && request.method === "POST") {
        const session = await requireSession(request, env);
        return jsonResponse(request, await updateAdminAccount(request, env, session, decodeURIComponent(adminStatusMatch[1])), 200, env);
      }
      const adminDeleteMatch = path.match(/^\/api\/admin\/accounts\/([^/]+)\/delete$/);
      if (adminDeleteMatch && request.method === "POST") {
        const session = await requireSession(request, env);
        return jsonResponse(request, await deleteAdminAccount(request, env, session, decodeURIComponent(adminDeleteMatch[1])), 200, env);
      }
      const adminMatch = path.match(/^\/api\/admin\/accounts\/([^/]+)$/);
      if (adminMatch && request.method === "PATCH") {
        const session = await requireSession(request, env);
        return jsonResponse(request, await updateAdminAccount(request, env, session, decodeURIComponent(adminMatch[1])), 200, env);
      }
      if (adminMatch && request.method === "DELETE") {
        const session = await requireSession(request, env);
        return jsonResponse(request, await deleteAdminAccount(request, env, session, decodeURIComponent(adminMatch[1])), 200, env);
      }
      return jsonResponse(request, { error: "not_found", message: "Không tìm thấy API." }, 404, env);
    } catch (error) {
      const status = error instanceof HttpError ? error.status : 500;
      const code = error instanceof HttpError ? error.code : "internal_error";
      const message = error instanceof HttpError ? error.message : "Máy chủ đang gặp lỗi. Vui lòng thử lại.";
      return jsonResponse(request, { error: code, message }, status, env);
    }
  }
};
