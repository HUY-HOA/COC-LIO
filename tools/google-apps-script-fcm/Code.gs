const LIO_APPS = [
  {
    id: 'coc-lio',
    name: 'COC-LIO',
    projectId: 'coc-lio-73de9',
    repository: 'HUY-HOA/COC-LIO',
    topic: 'coc-lio-announcements',
    legacyTopic: 'coc-lio-update-notices'
  },
  {
    id: 'autu-lio',
    name: 'AUTU-LIO',
    projectId: 'autu-lio-515207',
    repository: 'HUY-HOA/AUTU-LIO',
    topic: 'autu-lio-announcements',
    legacyTopic: 'autu-lio-update-notices'
  },
  {
    id: 'gps-lio',
    name: 'GPS-LIO',
    projectId: 'gps-lio',
    repository: 'HUY-HOA/GPS-LIO',
    topic: 'gps-lio-announcements',
    legacyTopic: 'gps-lio-update-notices'
  }
];

const PROPERTY_PREFIX = 'lio_fcm_release_';
const HANDLER_NAME = 'checkLioFcmReleases';
const CHECK_INTERVAL_MINUTES = 5;
const WIF_SUCCESS_MARKER = '<!-- LIO_FCM_WIF_SENT -->';
const FALLBACK_GRACE_MINUTES = 20;

/**
 * Run once after saving this file.
 * Saves the current stable release tags as baseline and creates exactly one
 * 5-minute trigger. Re-running this function replaces the old trigger.
 */
function setupLioFcmReleaseNotifier() {
  const properties = PropertiesService.getScriptProperties();

  LIO_APPS.forEach(function(app) {
    const key = PROPERTY_PREFIX + app.id;
    if (properties.getProperty(key)) return;

    const release = getLatestRelease_(app);
    properties.setProperty(key, release.tag_name);
    console.log('Baseline saved: ' + app.id + ' = ' + release.tag_name);
  });

  ScriptApp.getProjectTriggers().forEach(function(trigger) {
    if (trigger.getHandlerFunction() === HANDLER_NAME) {
      ScriptApp.deleteTrigger(trigger);
    }
  });

  ScriptApp.newTrigger(HANDLER_NAME)
    .timeBased()
    .everyMinutes(CHECK_INTERVAL_MINUTES)
    .create();

  console.log('Setup complete. One ' + CHECK_INTERVAL_MINUTES + '-minute trigger is installed.');
}

/**
 * Automatic release checker. Sends only when a stable GitHub release tag changes.
 */
function checkLioFcmReleases() {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(25000)) {
    console.log('Another release check is already running; skipping this cycle.');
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
        console.log('Baseline initialized: ' + app.id + ' = ' + release.tag_name);
        return;
      }

      if (previousTag === release.tag_name) return;

      // GitHub Actions/WIF is the primary sender. If it marked the Release,
      // save the baseline and do not send a duplicate notification.
      const releaseNotes = String(release.body || '');
      if (releaseNotes.indexOf(WIF_SUCCESS_MARKER) !== -1) {
        properties.setProperty(key, release.tag_name);
        console.log('WIF already sent FCM for ' + app.id + ' ' + release.tag_name + '; Apps Script skipped.');
        return;
      }

      // Give the primary GitHub Actions workflow time to authenticate, send FCM,
      // and write its success marker before this backup path is allowed to send.
      const publishedAt = Date.parse(release.published_at || release.created_at || '');
      const graceMilliseconds = FALLBACK_GRACE_MINUTES * 60 * 1000;
      if (!publishedAt || Date.now() - publishedAt < graceMilliseconds) {
        console.log('Waiting for WIF primary sender before Apps Script fallback: ' + app.id + ' ' + release.tag_name);
        return;
      }

      // No WIF success marker appeared within the grace period: use Apps Script fallback.
      sendReleaseNotification_(app, release);
      properties.setProperty(key, release.tag_name);
      console.log('Apps Script fallback accepted FCM for ' + app.id + ' ' + release.tag_name);
    });
  } finally {
    lock.releaseLock();
  }
}

/**
 * Web page for the app owner to send a custom notification.
 * Deploy this Apps Script as a Web App with:
 *   Execute as: Me
 *   Who has access: Only myself
 */
function doGet() {
  const appOptions = LIO_APPS.map(function(app) {
    return '<option value="' + escapeHtml_(app.id) + '">' +
      escapeHtml_(app.name) + '</option>';
  }).join('');

  const html = [
    '<!doctype html>',
    '<html><head><base target="_top">',
    '<meta name="viewport" content="width=device-width, initial-scale=1">',
    '<meta charset="utf-8">',
    '<title>LIO - Gửi thông báo</title>',
    '<style>',
    'body{font-family:Arial,sans-serif;background:#101318;color:#f2f4f8;margin:0;padding:20px}',
    '.box{max-width:560px;margin:20px auto;background:#1b2029;border:1px solid #343c49;border-radius:16px;padding:20px}',
    'h2{margin:0 0 8px;font-size:22px}p{color:#b9c1ce;line-height:1.5}',
    'label{display:block;margin:18px 0 7px;font-weight:600}',
    'input,select,textarea{box-sizing:border-box;width:100%;padding:13px;border-radius:10px;border:1px solid #465164;background:#111720;color:#fff;font-size:16px}',
    'textarea{min-height:130px;resize:vertical}',
    'button{width:100%;margin-top:20px;padding:14px;border:0;border-radius:10px;background:#3878ed;color:#fff;font-size:16px;font-weight:700}',
    'button:disabled{opacity:.55}',
    '#status{margin-top:16px;white-space:pre-wrap;line-height:1.5}',
    '.note{font-size:13px;color:#aab4c3}',
    '</style></head><body>',
    '<main class="box">',
    '<h2>Gửi thông báo LIO</h2>',
    '<p>Bảng điều khiển dành cho chủ sở hữu. Chọn ứng dụng, nhập tiêu đề và nội dung rồi gửi.</p>',
    '<label for="appId">Ứng dụng nhận thông báo</label>',
    '<select id="appId">',
    '<option value="all">Cả 3 ứng dụng</option>',
    appOptions,
    '</select>',
    '<label for="title">Tiêu đề</label>',
    '<input id="title" maxlength="100" placeholder="Nhập tiêu đề thông báo">',
    '<label for="body">Nội dung</label>',
    '<textarea id="body" maxlength="1000" placeholder="Nhập nội dung thông báo"></textarea>',
    '<p class="note">Thông báo được gửi đến cả topic cũ và mới để tương thích với các phiên bản APK đang sử dụng.</p>',
    '<button id="sendBtn" type="button" onclick="sendNotice()">GỬI THÔNG BÁO</button>',
    '<div id="status" role="status"></div>',
    '</main>',
    '<script>',
    'function sendNotice(){',
    '  var appId=document.getElementById("appId").value;',
    '  var title=document.getElementById("title").value.trim();',
    '  var body=document.getElementById("body").value.trim();',
    '  var status=document.getElementById("status");',
    '  var btn=document.getElementById("sendBtn");',
    '  if(!title||!body){status.textContent="Hãy nhập cả tiêu đề và nội dung.";return;}',
    '  if(!confirm("Gửi thông báo đến "+(appId==="all"?"cả 3 ứng dụng":appId.toUpperCase())+"?"))return;',
    '  btn.disabled=true;status.textContent="Đang gửi...";',
    '  google.script.run.withSuccessHandler(function(result){',
    '    btn.disabled=false;status.textContent=result.message;',
    '  }).withFailureHandler(function(error){',
    '    btn.disabled=false;status.textContent="Gửi thất bại: "+(error&&error.message?error.message:error);',
    '  }).sendOwnerLioNotification({appId:appId,title:title,body:body});',
    '}',
    '</script></body></html>'
  ].join('\n');

  return HtmlService.createHtmlOutput(html).setTitle('LIO - Gửi thông báo');
}

/**
 * Sends a custom owner notification to one app or all three apps.
 * Called by the web page above.
 */
function sendOwnerLioNotification(payload) {
  if (!payload || typeof payload !== 'object') {
    throw new Error('Dữ liệu gửi thông báo không hợp lệ.');
  }

  const appId = String(payload.appId || '').trim();
  const title = String(payload.title || '').trim();
  const body = String(payload.body || '').trim();

  if (!title || !body) {
    throw new Error('Bạn phải nhập tiêu đề và nội dung.');
  }
  if (title.length > 100 || body.length > 1000) {
    throw new Error('Tiêu đề tối đa 100 ký tự, nội dung tối đa 1000 ký tự.');
  }

  const targets = appId === 'all'
    ? LIO_APPS
    : LIO_APPS.filter(function(app) { return app.id === appId; });

  if (targets.length === 0) {
    throw new Error('Ứng dụng được chọn không hợp lệ.');
  }

  const results = [];
  targets.forEach(function(app) {
    const accepted = sendToAppTopics_(
      app,
      title,
      body,
      'owner_notice',
      '',
      ''
    );
    results.push(app.name + ': ' + accepted + ' topic');
  });

  return {
    ok: true,
    message: 'FCM đã tiếp nhận thông báo.\n' + results.join('\n') +
      '\nLưu ý: thiết bị nhận được hay không còn phụ thuộc việc đã đăng ký topic và bật quyền thông báo.'
  };
}

/**
 * Optional FCM test. Sends one test notification to both topics of all apps.
 */
function sendLioFcmTestNotifications() {
  LIO_APPS.forEach(function(app) {
    sendToAppTopics_(
      app,
      app.name + ' — thử thông báo',
      'Đây là thông báo kiểm tra FCM.',
      'fcm_test',
      'test',
      'test'
    );
    console.log('Test FCM accepted: ' + app.id);
  });
}

/**
 * Removes only the automatic release-check trigger.
 */
function stopLioFcmReleaseNotifier() {
  ScriptApp.getProjectTriggers().forEach(function(trigger) {
    if (trigger.getHandlerFunction() === HANDLER_NAME) {
      ScriptApp.deleteTrigger(trigger);
    }
  });
  console.log('LIO FCM release notifier trigger removed.');
}

function getLatestRelease_(app) {
  const url = 'https://api.github.com/repos/' + app.repository + '/releases/latest';
  const response = UrlFetchApp.fetch(url, {
    method: 'get',
    headers: {
      Accept: 'application/vnd.github+json',
      'X-GitHub-Api-Version': '2022-11-28',
      'User-Agent': 'LIO-FCM-Release-Notifier'
    },
    muteHttpExceptions: true
  });

  const status = response.getResponseCode();
  const responseText = response.getContentText();

  if (status !== 200) {
    throw new Error('GitHub release lookup failed for ' + app.id + ' (HTTP ' + status + ').');
  }

  const release = JSON.parse(responseText);
  if (!release.tag_name || release.draft || release.prerelease) {
    throw new Error('No valid stable GitHub release found for ' + app.id + '.');
  }

  return release;
}

function sendReleaseNotification_(app, release) {
  const version = String(release.tag_name || '').replace(/^v/i, '');
  const title = app.name + ' có bản cập nhật mới';
  const body = 'Phiên bản ' + version + ' đã sẵn sàng. Mở ' + app.name + ' để kiểm tra cập nhật.';

  sendToAppTopics_(
    app,
    title,
    body,
    'app_update',
    String(release.tag_name || ''),
    version
  );
}

function sendToAppTopics_(app, title, body, eventType, releaseTag, versionName) {
  const accessToken = ScriptApp.getOAuthToken();
  if (!accessToken) throw new Error('Google OAuth token unavailable.');

  const topics = [app.legacyTopic, app.topic].filter(function(topic, index, all) {
    return topic && all.indexOf(topic) === index;
  });

  let accepted = 0;

  topics.forEach(function(topic) {
    const payload = {
      message: {
        topic: topic,
        notification: {
          title: title,
          body: body
        },
        data: {
          // Legacy released APKs require type=app_update and title/body.
          type: 'app_update',
          title: title,
          body: body,
          appId: app.id,
          event: eventType,
          releaseTag: String(releaseTag || ''),
          versionName: String(versionName || '')
        },
        android: {
          priority: 'HIGH'
        }
      }
    };

    const url = 'https://fcm.googleapis.com/v1/projects/' +
      encodeURIComponent(app.projectId) + '/messages:send';

    const response = UrlFetchApp.fetch(url, {
      method: 'post',
      contentType: 'application/json',
      headers: {
        Authorization: 'Bearer ' + accessToken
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
      // The error below reports the HTTP status and a short response excerpt.
    }

    if (status < 200 || status >= 300 || !result.name) {
      const apiMessage = result.error && result.error.message
        ? String(result.error.message).slice(0, 300)
        : responseText.slice(0, 300);
      throw new Error(
        'FCM send failed for ' + app.id + ' topic ' + topic +
        ' (HTTP ' + status + '): ' + apiMessage
      );
    }

    accepted++;
    console.log('FCM accepted: ' + app.id + ' topic ' + topic);
  });

  if (accepted === 0) {
    throw new Error('No FCM topic was configured for ' + app.id + '.');
  }

  return accepted;
}

function escapeHtml_(value) {
  return String(value).replace(/[&<>"']/g, function(character) {
    return {
      '&': '&amp;',
      '<': '&lt;',
      '>': '&gt;',
      '"': '&quot;',
      "'": '&#39;'
    }[character];
  });
}
