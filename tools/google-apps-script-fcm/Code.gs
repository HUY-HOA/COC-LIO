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


/**
 * One-time Google Cloud setup helper for GitHub OIDC / Workload Identity Federation.
 * Run this from the Apps Script editor after adding the cloud-platform OAuth scope.
 * It creates/updates only the named LIO resources and preserves existing IAM bindings.
 * It never creates or downloads a Service Account JSON key.
 */
function setupLioGoogleCloudWif() {
  const projects = [
    { id: 'coc-lio-73de9', number: '854984158580' },
    { id: 'autu-lio-515207', number: '45851070932' },
    { id: 'gps-lio', number: '439668994564' }
  ];

  console.log('Starting LIO Google Cloud WIF setup. No JSON key will be created.');

  // Enable only the APIs needed for the WIF sender and project IAM changes.
  ensureLioGoogleApis_('854984158580', [
    'iam.googleapis.com',
    'cloudresourcemanager.googleapis.com',
    'iamcredentials.googleapis.com',
    'sts.googleapis.com',
    'fcm.googleapis.com'
  ]);
  ensureLioGoogleApis_('45851070932', [
    'cloudresourcemanager.googleapis.com',
    'fcm.googleapis.com'
  ]);
  ensureLioGoogleApis_('439668994564', [
    'cloudresourcemanager.googleapis.com',
    'fcm.googleapis.com'
  ]);

  Utilities.sleep(5000);

  const projectNumber = '854984158580';
  const poolId = 'lio-github-pool';
  const providerId = 'github-lio';
  const poolResource = 'projects/' + projectNumber +
    '/locations/global/workloadIdentityPools/' + poolId;
  const providerResource = poolResource + '/providers/' + providerId;

  ensureLioWorkloadIdentityPool_(poolResource);
  ensureLioGitHubOidcProvider_(providerResource);

  const serviceAccountEmail =
    'lio-fcm-sender@coc-lio-73de9.iam.gserviceaccount.com';
  ensureLioServiceAccount_(serviceAccountEmail);

  const repositoryMembers = [
    'principalSet://iam.googleapis.com/' + poolResource +
      '/attribute.repository/HUY-HOA/COC-LIO',
    'principalSet://iam.googleapis.com/' + poolResource +
      '/attribute.repository/HUY-HOA/AUTU-LIO',
    'principalSet://iam.googleapis.com/' + poolResource +
      '/attribute.repository/HUY-HOA/GPS-LIO'
  ];

  ensureLioServiceAccountBinding_(
    serviceAccountEmail,
    'roles/iam.workloadIdentityUser',
    repositoryMembers
  );

  projects.forEach(function(project) {
    ensureLioProjectBinding_(
      project.id,
      'roles/firebasecloudmessaging.admin',
      ['serviceAccount:' + serviceAccountEmail]
    );
  });

  // Keep Apps Script ready as the 5-minute automatic fallback.
  setupLioFcmReleaseNotifier();

  console.log('LIO WIF setup completed.');
  console.log('Provider: ' + providerResource);
  console.log('Service Account: ' + serviceAccountEmail);
  console.log('GitHub repositories allowed: HUY-HOA/COC-LIO, HUY-HOA/AUTU-LIO, HUY-HOA/GPS-LIO');
  console.log('Next: wait 5 minutes for IAM propagation, then use a new GitHub Release to test.');
  return {
    provider: providerResource,
    serviceAccount: serviceAccountEmail,
    status: 'configured'
  };
}

function ensureLioGoogleApis_(projectNumber, services) {
  const missing = [];

  services.forEach(function(service) {
    const url = 'https://serviceusage.googleapis.com/v1/projects/' +
      projectNumber + '/services/' + service;
    const response = lioGoogleCloudRequest_('get', url, null, [200, 404]);
    if (response.status !== 200 || response.data.state !== 'ENABLED') {
      missing.push(service);
    } else {
      console.log('API already enabled: ' + projectNumber + ' / ' + service);
    }
  });

  if (missing.length === 0) return;

  console.log('Enabling APIs for project ' + projectNumber + ': ' + missing.join(', '));
  const enableUrl = 'https://serviceusage.googleapis.com/v1/projects/' +
    projectNumber + '/services:batchEnable';
  const result = lioGoogleCloudRequest_('post', enableUrl, {
    serviceIds: missing
  }, [200]);

  if (result.data && result.data.name) {
    waitForLioGoogleOperation_(
      'https://serviceusage.googleapis.com/v1/',
      result.data,
      'Service Usage API enablement'
    );
  }
  console.log('API enablement accepted for project ' + projectNumber);
}

function ensureLioWorkloadIdentityPool_(resourceName) {
  const getUrl = 'https://iam.googleapis.com/v1/' + resourceName;
  const existing = lioGoogleCloudRequest_('get', getUrl, null, [200, 404]);
  if (existing.status === 200) {
    console.log('Workload Identity Pool already exists: ' + resourceName);
    return;
  }

  const slash = resourceName.lastIndexOf('/');
  const poolCollection = '/workloadIdentityPools/';
  const collectionIndex = resourceName.lastIndexOf(poolCollection);
  if (collectionIndex === -1) {
    throw new Error('Invalid Workload Identity Pool resource name: ' + resourceName);
  }
  const parent = resourceName.substring(0, collectionIndex);
  const poolId = resourceName.substring(slash + 1);
  const createUrl = 'https://iam.googleapis.com/v1/' + parent +
    poolCollection + '?workloadIdentityPoolId=' +
    encodeURIComponent(poolId);

  const created = lioGoogleCloudRequest_('post', createUrl, {
    displayName: 'LIO GitHub Releases',
    description: 'Identity pool for GitHub Actions sending LIO app FCM notifications.',
    disabled: false
  }, [200]);

  if (created.data && created.data.name) {
    waitForLioGoogleOperation_(
      'https://iam.googleapis.com/v1/',
      created.data,
      'Workload Identity Pool creation'
    );
  }
  console.log('Workload Identity Pool created: ' + resourceName);
}

function ensureLioGitHubOidcProvider_(resourceName) {
  const getUrl = 'https://iam.googleapis.com/v1/' + resourceName;
  const expected = {
    displayName: 'GitHub LIO',
    description: 'GitHub Actions from the three LIO repositories on main.',
    disabled: false,
    oidc: {
      // GitHub's actual OIDC issuer claim has no trailing slash.
      issuerUri: 'https://token.actions.githubusercontent.com'
    },
    attributeMapping: {
      'google.subject': 'assertion.sub',
      'attribute.repository': 'assertion.repository',
      'attribute.repository_owner': 'assertion.repository_owner',
      'attribute.ref': 'assertion.ref'
    },
    attributeCondition:
      "assertion.repository_owner == 'HUY-HOA' && " +
      "assertion.repository in ['HUY-HOA/COC-LIO', 'HUY-HOA/AUTU-LIO', 'HUY-HOA/GPS-LIO'] && " +
      "assertion.ref == 'refs/heads/main'"
  };

  const existing = lioGoogleCloudRequest_('get', getUrl, null, [200, 404]);
  if (existing.status === 404) {
    const parent = resourceName.substring(0, resourceName.lastIndexOf('/'));
    const providerId = resourceName.substring(resourceName.lastIndexOf('/') + 1);
    const createUrl = 'https://iam.googleapis.com/v1/' + parent +
      '/providers?workloadIdentityPoolProviderId=' +
      encodeURIComponent(providerId);
    const created = lioGoogleCloudRequest_('post', createUrl, expected, [200]);
    if (created.data && created.data.name) {
      waitForLioGoogleOperation_(
        'https://iam.googleapis.com/v1/',
        created.data,
        'GitHub OIDC Provider creation'
      );
    }
    console.log('GitHub OIDC Provider created: ' + resourceName);
    return;
  }

  // Update this named provider to the expected restricted GitHub configuration.
  // Only the provider fields owned by this setup are changed.
  const patchUrl = getUrl + '?updateMask=' +
    encodeURIComponent('displayName,description,disabled,oidc,attributeMapping,attributeCondition');
  const patchBody = Object.assign({ name: resourceName }, expected);
  const patched = lioGoogleCloudRequest_('patch', patchUrl, patchBody, [200]);
  if (patched.data && patched.data.name) {
    waitForLioGoogleOperation_(
      'https://iam.googleapis.com/v1/',
      patched.data,
      'GitHub OIDC Provider update'
    );
  }
  console.log('GitHub OIDC Provider verified/updated: ' + resourceName);
}

function ensureLioServiceAccount_(email) {
  const projectId = 'coc-lio-73de9';
  const resource = 'projects/' + projectId + '/serviceAccounts/' +
    encodeURIComponent(email);
  const getUrl = 'https://iam.googleapis.com/v1/' + resource;
  const existing = lioGoogleCloudRequest_('get', getUrl, null, [200, 404]);

  if (existing.status === 200) {
    console.log('Service Account already exists: ' + email);
    return;
  }

  const createUrl = 'https://iam.googleapis.com/v1/projects/' +
    projectId + '/serviceAccounts';
  lioGoogleCloudRequest_('post', createUrl, {
    accountId: 'lio-fcm-sender',
    serviceAccount: {
      displayName: 'LIO FCM Sender',
      description: 'Sends FCM notifications for COC-LIO, AUTU-LIO and GPS-LIO through GitHub OIDC.'
    }
  }, [200]);
  console.log('Service Account created: ' + email);
}

function ensureLioServiceAccountBinding_(email, role, members) {
  const resource = 'projects/coc-lio-73de9/serviceAccounts/' +
    encodeURIComponent(email);
  const getUrl = 'https://iam.googleapis.com/v1/' + resource + ':getIamPolicy';
  const policyResult = lioGoogleCloudRequest_('post', getUrl, {
    options: { requestedPolicyVersion: 3 }
  }, [200]);

  const policy = policyResult.data || {};
  addLioIamMembers_(policy, role, members);

  const setUrl = 'https://iam.googleapis.com/v1/' + resource + ':setIamPolicy';
  lioGoogleCloudRequest_('post', setUrl, {
    policy: policy,
    updateMask: 'bindings,etag'
  }, [200]);
  console.log('Service Account role configured: ' + role);
}

function ensureLioProjectBinding_(projectId, role, members) {
  const getUrl = 'https://cloudresourcemanager.googleapis.com/v1/projects/' +
    projectId + ':getIamPolicy';
  const policyResult = lioGoogleCloudRequest_('post', getUrl, {
    options: { requestedPolicyVersion: 3 }
  }, [200]);

  const policy = policyResult.data || {};
  addLioIamMembers_(policy, role, members);

  const setUrl = 'https://cloudresourcemanager.googleapis.com/v1/projects/' +
    projectId + ':setIamPolicy';
  lioGoogleCloudRequest_('post', setUrl, {
    policy: policy,
    updateMask: 'bindings,etag'
  }, [200]);
  console.log('Project role configured: ' + projectId + ' / ' + role);
}

function addLioIamMembers_(policy, role, members) {
  if (!policy.bindings) policy.bindings = [];

  let binding = policy.bindings.find(function(item) {
    return item.role === role && !item.condition;
  });

  if (!binding) {
    binding = { role: role, members: [] };
    policy.bindings.push(binding);
  }
  if (!binding.members) binding.members = [];

  members.forEach(function(member) {
    if (binding.members.indexOf(member) === -1) {
      binding.members.push(member);
    }
  });

  policy.version = 3;
}

function waitForLioGoogleOperation_(apiBase, operation, label) {
  if (!operation || !operation.name) return;

  const operationUrl = apiBase + operation.name;
  for (let attempt = 0; attempt < 45; attempt++) {
    if (operation.done) {
      if (operation.error) {
        throw new Error(label + ' failed: ' + JSON.stringify(operation.error));
      }
      return;
    }

    Utilities.sleep(1500);
    const result = lioGoogleCloudRequest_('get', operationUrl, null, [200]);
    operation = result.data || {};
  }

  throw new Error(label + ' is still running. Run setupLioGoogleCloudWif again to verify and continue.');
}

function lioGoogleCloudRequest_(method, url, body, acceptedStatuses) {
  const options = {
    method: String(method || 'get').toLowerCase(),
    headers: {
      Authorization: 'Bearer ' + ScriptApp.getOAuthToken()
    },
    muteHttpExceptions: true
  };

  if (body !== null && body !== undefined) {
    options.contentType = 'application/json';
    options.payload = JSON.stringify(body);
  }

  const response = UrlFetchApp.fetch(url, options);
  const status = response.getResponseCode();
  const text = response.getContentText();
  let data = {};
  if (text) {
    try {
      data = JSON.parse(text);
    } catch (ignored) {
      data = { raw: text.slice(0, 500) };
    }
  }

  if (acceptedStatuses.indexOf(status) === -1) {
    const message = data.error && data.error.message
      ? data.error.message
      : text.slice(0, 700);
    throw new Error(
      'Google Cloud API ' + method.toUpperCase() + ' failed (HTTP ' +
      status + '): ' + message
    );
  }

  return { status: status, data: data };
}
