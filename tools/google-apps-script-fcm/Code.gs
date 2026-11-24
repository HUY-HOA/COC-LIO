const LIO_APPS = [
  {
    id: "coc-lio",
    name: "COC-LIO",
    projectId: "coc-lio-73de9",
    repository: "HUY-HOA/COC-LIO",
    topic: "coc-lio-announcements",
    legacyTopic: "coc-lio-update-notices",
    channelId: "coc_lio_push_updates"
  },
  {
    id: "autu-lio",
    name: "AUTU-LIO",
    projectId: "autu-lio-515207",
    repository: "HUY-HOA/AUTU-LIO",
    topic: "autu-lio-announcements",
    legacyTopic: "autu-lio-update-notices",
    channelId: "autu_lio_push_updates"
  },
  {
    id: "gps-lio",
    name: "GPS-LIO",
    projectId: "gps-lio",
    repository: "HUY-HOA/GPS-LIO",
    topic: "gps-lio-announcements",
    legacyTopic: "gps-lio-update-notices",
    channelId: "gps_lio_push_updates"
  }
];

const PROPERTY_PREFIX = "lio_fcm_release_";
const HANDLER_NAME = "checkLioFcmReleases";

/**
 * Run once from the Apps Script editor.
 * Stores the currently published tags as the baseline and installs one 15-minute trigger.
 * It does not send notifications during setup.
 */
function setupLioFcmReleaseNotifier() {
  const properties = PropertiesService.getScriptProperties();

  LIO_APPS.forEach(function(app) {
    const key = PROPERTY_PREFIX + app.id;
    if (properties.getProperty(key)) return;

    const release = getLatestRelease_(app);
    properties.setProperty(key, release.tag_name);
    console.log("Baseline saved: " + app.id + " = " + release.tag_name);
  });

  const existing = ScriptApp.getProjectTriggers().some(function(trigger) {
    return trigger.getHandlerFunction() === HANDLER_NAME;
  });

  if (!existing) {
    ScriptApp.newTrigger(HANDLER_NAME)
      .timeBased()
      .everyMinutes(15)
      .create();
  }

  console.log("Setup complete. One 15-minute trigger is installed.");
}

/**
 * Trigger handler. Sends only when the latest stable GitHub release tag changes.
 * The saved tag is updated only after FCM accepts the message.
 */
function checkLioFcmReleases() {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(25000)) {
    console.log("Another release check is already running; skipping this cycle.");
    return;
  }

  try {
    const properties = PropertiesService.getScriptProperties();

    LIO_APPS.forEach(function(app) {
      const release = getLatestRelease_(app);
      const key = PROPERTY_PREFIX + app.id;
      const previousTag = properties.getProperty(key);

      if (!previousTag) {
        properties.setProperty(key, release.tag_name);
        console.log("Baseline initialized: " + app.id + " = " + release.tag_name);
        return;
      }

      if (previousTag === release.tag_name) return;

      sendFcm_(app, release, false);
      properties.setProperty(key, release.tag_name);
      console.log("FCM accepted new release: " + app.id + " " + release.tag_name);
    });
  } finally {
    lock.releaseLock();
  }
}

/**
 * Optional manual test. This sends one test notification to every app topic,
 * so run it only when you are ready to notify all devices subscribed to those topics.
 */
function sendLioFcmTestNotifications() {
  LIO_APPS.forEach(function(app) {
    const testRelease = {
      tag_name: "test",
      html_url: "https://github.com/" + app.repository + "/releases"
    };
    sendFcm_(app, testRelease, true);
    console.log("Test FCM accepted: " + app.id);
  });
}

/**
 * Removes only the trigger created by this notifier.
 */
function stopLioFcmReleaseNotifier() {
  ScriptApp.getProjectTriggers().forEach(function(trigger) {
    if (trigger.getHandlerFunction() === HANDLER_NAME) {
      ScriptApp.deleteTrigger(trigger);
    }
  });
  console.log("LIO FCM release notifier trigger removed.");
}

function getLatestRelease_(app) {
  const url = "https://api.github.com/repos/" + app.repository + "/releases/latest";
  const response = UrlFetchApp.fetch(url, {
    method: "get",
    headers: {
      Accept: "application/vnd.github+json",
      "X-GitHub-Api-Version": "2022-11-28",
      "User-Agent": "LIO-FCM-Release-Notifier"
    },
    muteHttpExceptions: true
  });

  const status = response.getResponseCode();
  const text = response.getContentText();

  if (status !== 200) {
    throw new Error("GitHub release lookup failed for " + app.id + " (HTTP " + status + ").");
  }

  const release = JSON.parse(text);
  if (!release.tag_name || release.draft || release.prerelease) {
    throw new Error("No valid stable GitHub release found for " + app.id + ".");
  }

  return release;
}

function sendFcm_(app, release, isTest) {
  const accessToken = ScriptApp.getOAuthToken();
  if (!accessToken) throw new Error("Google OAuth token unavailable.");

  const version = String(release.tag_name || "").replace(/^v/i, "");
  const title = isTest ? app.name + " — thử thông báo" : app.name + " có bản cập nhật mới";
  const body = isTest
    ? "Đây là thông báo kiểm tra FCM."
    : "Phiên bản " + version + " đã sẵn sàng. Mở " + app.name + " để kiểm tra cập nhật.";

  // Old published APKs use the *-update-notices topic; current source uses
  // the *-announcements topic. Send to both until old APKs are retired.
  const topics = [app.legacyTopic, app.topic].filter(function(topic, index, all) {
    return topic && all.indexOf(topic) === index;
  });
  const messageNames = [];

  topics.forEach(function(topic) {
    const payload = {
      message: {
        topic: topic,
        notification: {
          title: title,
          body: body
        },
        data: {
          // Legacy released APKs require type/title/body. Current APK source
          // reads notification.title/body or data.title/body.
          type: "app_update",
          title: title,
          body: body,
          appId: app.id,
          event: isTest ? "fcm_test" : "app_update",
          releaseTag: String(release.tag_name || ""),
          versionName: isTest ? "test" : version
        },
        android: {
          priority: "HIGH"
        }
      }
    };

    const url = "https://fcm.googleapis.com/v1/projects/" +
      encodeURIComponent(app.projectId) + "/messages:send";

    const response = UrlFetchApp.fetch(url, {
      method: "post",
      contentType: "application/json",
      headers: {
        Authorization: "Bearer " + accessToken
      },
      payload: JSON.stringify(payload),
      muteHttpExceptions: true
    });

    const status = response.getResponseCode();
    const responseText = response.getContentText();
    let result = {};
    try {
      result = JSON.parse(responseText);
    } catch (ignored) {
      // The error below reports only the status and a short response excerpt.
    }

    if (status < 200 || status >= 300 || !result.name) {
      const apiMessage = result.error && result.error.message
        ? String(result.error.message).slice(0, 300)
        : responseText.slice(0, 300);
      throw new Error(
        "FCM send failed for " + app.id + " topic " + topic +
        " (HTTP " + status + "): " + apiMessage
      );
    }

    messageNames.push(result.name);
    console.log("FCM accepted: " + app.id + " topic " + topic);
  });

  if (messageNames.length === 0) {
    throw new Error("No FCM topic was configured for " + app.id + ".");
  }
  return messageNames;
}
