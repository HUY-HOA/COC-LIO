import test from "node:test";
import assert from "node:assert/strict";
import { normalizeEmail, sanitizeDeviceInfo } from "../src/index.js";

test("normalizeEmail trims and lowercases addresses", () => {
  assert.equal(normalizeEmail("  Owner@Example.COM "), "owner@example.com");
});

test("sanitizeDeviceInfo keeps only allowed bounded technical fields", () => {
  const result = sanitizeDeviceInfo({
    deviceManufacturer: " Google ",
    deviceModel: "Pixel",
    networkType: "WIFI",
    networkStatus: "CONNECTED",
    networkValidated: true,
    screenWidthPx: 1080,
    screenHeightPx: 2400,
    unexpectedIpAddress: "192.0.2.1",
    imei: "not-allowed"
  });
  assert.equal(result.deviceManufacturer, "Google");
  assert.equal(result.deviceModel, "Pixel");
  assert.equal(result.networkType, "WIFI");
  assert.equal(result.networkValidated, true);
  assert.equal(result.screenWidthPx, 1080);
  assert.equal("unexpectedIpAddress" in result, false);
  assert.equal("imei" in result, false);
});

test("sanitizeDeviceInfo bounds untrusted values", () => {
  const result = sanitizeDeviceInfo({
    deviceModel: "M".repeat(500),
    networkType: "NOT_A_NETWORK",
    screenWidthPx: -1
  });
  assert.equal(result.deviceModel.length, 100);
  assert.equal(result.networkType, "OTHER");
  assert.equal(result.screenWidthPx, 0);
});
