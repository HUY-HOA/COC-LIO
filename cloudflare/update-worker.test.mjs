import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

const source = await readFile(new URL("./update-worker.js", import.meta.url), "utf8");
const workerModuleUrl = "data:text/javascript;base64," + Buffer.from(source).toString("base64");
const worker = (await import(workerModuleUrl)).default;

test("update proxy rejects release tags with prerelease suffixes", async () => {
  const originalFetch = globalThis.fetch;
  let calls = 0;
  globalThis.fetch = async input => {
    calls++;
    assert.match(String(input), /api\.github\.com\/repos\/HUY-HOA\/COC-LIO\/releases\/latest$/);
    return new Response(JSON.stringify({
      tag_name: "v2.0.0-beta1",
      assets: []
    }), { status: 200, headers: { "content-type": "application/json" } });
  };

  try {
    const response = await worker.fetch(
      new Request("https://coc-lio-updates.example.workers.dev/v1/latest"),
      {}
    );
    assert.equal(response.status, 502);
    assert.deepEqual(await response.json(), { error: "update_metadata_unavailable" });
    assert.equal(calls, 1, "invalid versions should be rejected before source or asset lookups");
  } finally {
    globalThis.fetch = originalFetch;
  }
});

test("update proxy publishes a valid numeric release and ignores invalid mandatory policy", async () => {
  const originalFetch = globalThis.fetch;
  const apkSha = "a".repeat(64);
  const sourceFile = Buffer.from('applicationId = "com.coc.lio"\n').toString("base64");
  globalThis.fetch = async input => {
    const url = new URL(String(input));
    if (url.pathname.endsWith("/releases/latest")) {
      return new Response(JSON.stringify({
        tag_name: "v2.0.0",
        published_at: "2026-11-27T00:00:00Z",
        body: "Release notes",
        assets: [{
          name: "COC-LIO.apk",
          url: "https://api.github.com/repos/HUY-HOA/COC-LIO/releases/assets/1",
          browser_download_url: "https://github.com/HUY-HOA/COC-LIO/releases/download/v2.0.0/COC-LIO.apk",
          size: 1024,
          digest: "sha256:" + apkSha
        }]
      }), { status: 200, headers: { "content-type": "application/json" } });
    }
    if (url.pathname.endsWith("/contents/app/build.gradle.kts")) {
      return new Response(JSON.stringify({ content: sourceFile, encoding: "base64" }), {
        status: 200, headers: { "content-type": "application/json" }
      });
    }
    if (url.pathname === "/api/app-update-policy") {
      return new Response(JSON.stringify({
        mandatory: true,
        requiredVersion: "2.0.0-beta1"
      }), { status: 200, headers: { "content-type": "application/json" } });
    }
    throw new Error("Unexpected updater request: " + url.href);
  };

  try {
    const response = await worker.fetch(
      new Request("https://coc-lio-updates.example.workers.dev/v1/latest"),
      {}
    );
    assert.equal(response.status, 200);
    const manifest = await response.json();
    assert.equal(manifest.versionName, "2.0.0");
    assert.equal(manifest.tag, "v2.0.0");
    assert.equal(manifest.sha256, apkSha);
    assert.equal(manifest.mandatory, false);
    assert.equal(manifest.requiredVersion, null);
  } finally {
    globalThis.fetch = originalFetch;
  }
});
