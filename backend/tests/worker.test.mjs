import test from "node:test";
import assert from "node:assert/strict";
import worker, { normalizeEmail, sanitizeDeviceInfo, hasRequiredAccountConsent } from "../src/index.js";

test("normalizeEmail trims and lowercases addresses", () => {
  assert.equal(normalizeEmail("  Owner@Example.COM "), "owner@example.com");
});

test("sanitizeDeviceInfo keeps only the minimal account-support fields", () => {
  const result = sanitizeDeviceInfo({
    deviceManufacturer: " Google ",
    deviceModel: "Pixel",
    androidVersion: "16",
    appVersionName: "1.0.0",
    networkType: "WIFI",
    networkStatus: "CONNECTED",
    networkValidated: true,
    screenWidthPx: 1080,
    screenHeightPx: 2400,
    supportedAbis: "arm64-v8a",
    timeZoneId: "Asia/Ho_Chi_Minh",
    unexpectedIpAddress: "192.0.2.1",
    imei: "not-allowed"
  });
  assert.equal(result.deviceManufacturer, "Google");
  assert.equal(result.deviceModel, "Pixel");
  assert.equal(result.androidVersion, "16");
  assert.equal(result.appVersionName, "1.0.0");
  assert.equal("networkType" in result, false);
  assert.equal("screenWidthPx" in result, false);
  assert.equal("supportedAbis" in result, false);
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

test("required account consent gates account data access", () => {
  assert.equal(hasRequiredAccountConsent({ required_consent_version: 3 }), true);
  assert.equal(hasRequiredAccountConsent({ required_consent_version: 2 }), false);
  assert.equal(hasRequiredAccountConsent({ required_consent_version: 1 }), false);
  assert.equal(hasRequiredAccountConsent({ required_consent_version: 0 }), false);
  assert.equal(hasRequiredAccountConsent({}), false);
});

test("Worker hosts updated legal pages on Cloudflare", async () => {
  const base = "https://coc-lio-auth-api.example.workers.dev";
  const terms = await worker.fetch(new Request(base + "/terms"), {});
  const privacy = await worker.fetch(new Request(base + "/privacy"), {});
  assert.equal(terms.status, 200);
  assert.equal(privacy.status, 200);
  assert.match(terms.headers.get("content-type"), /text\/html/);
  assert.match(privacy.headers.get("content-type"), /text\/html/);
  assert.match(await terms.text(), /Điều khoản sử dụng/);
  assert.match(await privacy.text(), /Cloudflare D1/);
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
