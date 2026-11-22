import test from "node:test";
import assert from "node:assert/strict";
import { normalizeEmail, sanitizeDeviceInfo } from "../src/index.js";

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

test("required account consent gates account data access", async () => {
  const { hasRequiredAccountConsent } = await import("../src/index.js");
  assert.equal(hasRequiredAccountConsent({ required_consent_version: 2 }), true);
  assert.equal(hasRequiredAccountConsent({ required_consent_version: 1 }), false);
  assert.equal(hasRequiredAccountConsent({ required_consent_version: 0 }), false);
  assert.equal(hasRequiredAccountConsent({}), false);
});
