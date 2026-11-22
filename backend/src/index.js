const encoder = new TextEncoder();
const REQUIRED_CONSENT_VERSION = 3;
const TERMS_HTML = "<!doctype html>\n<html lang=\"vi\">\n<head>\n  <meta charset=\"utf-8\">\n  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n  <meta name=\"description\" content=\"Điều khoản sử dụng ứng dụng Android COC-LIO.\">\n  <meta name=\"theme-color\" content=\"#101827\">\n  <link rel=\"canonical\" href=\"https://coc-lio-auth-api.coc-lio-huyhoahaikba.workers.dev/terms\">\n  <title>Điều khoản sử dụng — AILIO | COC-LIO</title>\n  <style>\n    :root{color-scheme:dark;--bg:#0b1220;--line:#263b55;--text:#eef5ff;--muted:#b4c3d7;--cyan:#48e8e8}\n    *{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.75 system-ui,-apple-system,\"Segoe UI\",sans-serif}.wrap{width:min(900px,calc(100% - 32px));margin:auto}\n    header{padding:22px 0;border-bottom:1px solid var(--line)}header a,a{color:var(--cyan);text-decoration:none}a:hover{text-decoration:underline}.brand{font-weight:850;letter-spacing:.12em}\n    main{padding:38px 0 56px}h1{font-size:clamp(1.9rem,5vw,2.7rem);line-height:1.2;margin:14px 0}h2{font-size:1.2rem;margin:30px 0 8px;color:#bdefff}p,li{color:var(--muted)}ul{padding-left:24px}.meta{color:#8fa8c5;font-size:.92rem}footer{border-top:1px solid var(--line);padding:20px 0 32px;color:var(--muted);font-size:.9rem}\n  </style>\n</head>\n<body>\n  <header><div class=\"wrap\"><a class=\"brand\" href=\"/\">AILIO</a> · <a href=\"/\">Trang chủ COC-LIO</a> · <a href=\"/privacy\">Quyền riêng tư</a></div></header>\n  <main class=\"wrap\">\n    <p class=\"meta\">Có hiệu lực từ ngày 23 tháng 11 năm 2026</p>\n    <h1>Điều khoản sử dụng</h1>\n    <p>Điều khoản này áp dụng cho ứng dụng Android COC-LIO do thương hiệu AILIO vận hành. Khi cài đặt hoặc sử dụng ứng dụng, bạn đồng ý tuân thủ các điều khoản dưới đây.</p>\n\n    <h2>1. Mục đích và phạm vi</h2>\n    <p>COC-LIO là công cụ cộng đồng độc lập giúp người chơi xem và so sánh dữ liệu làng Clash of Clans từ JSON do chính người chơi xuất. Ứng dụng không đăng nhập vào Supercell ID, không yêu cầu mật khẩu trò chơi và không tự truy cập tài khoản trò chơi của bạn.</p>\n\n    <h2>2. Tư cách độc lập</h2>\n    <p>COC-LIO không thuộc sở hữu, không liên kết, không được tài trợ và không được Supercell chứng thực. Clash of Clans, tên gọi, hình ảnh và tài sản liên quan thuộc về Supercell hoặc chủ sở hữu tương ứng. Việc sử dụng nội dung trò chơi phải tuân thủ <a href=\"https://supercell.com/en/fan-content-policy/\" target=\"_blank\" rel=\"noopener noreferrer\">Chính sách nội dung người hâm mộ của Supercell</a> và các quy định áp dụng.</p>\n\n    <h2>3. Trách nhiệm của người dùng</h2>\n    <ul>\n      <li>Chỉ nhập hoặc đồng bộ dữ liệu mà bạn có quyền sử dụng.</li>\n      <li>Không sử dụng ứng dụng để xâm phạm quyền riêng tư, quyền sở hữu trí tuệ hoặc quyền của người khác.</li>\n      <li>Bảo vệ tài khoản Google và thiết bị của bạn; không chia sẻ thông tin đăng nhập.</li>\n      <li>Chỉ cung cấp dữ liệu cần thiết cho tính năng tài khoản; không gửi dữ liệu cá nhân của người khác nếu không có quyền phù hợp.</li>\n    </ul>\n\n    <h2>4. Độ chính xác của dữ liệu</h2>\n    <p>COC-LIO phân tích dữ liệu từ bản JSON mà người dùng cung cấp. Dữ liệu có thể không đầy đủ, không còn mới hoặc thay đổi theo bản cập nhật của trò chơi và nguồn dữ liệu tham chiếu. Đồng hồ nâng cấp và trạng thái hiển thị là ước tính từ dữ liệu đã nhập; bạn cần nhập JSON mới để xác nhận thay đổi trong trò chơi.</p>\n\n    <h2>5. Tài khoản và dịch vụ trực tuyến</h2>\n    <p>Đăng nhập Google được xác thực thông qua Cloudflare Worker. Hồ sơ tài khoản, vai trò, trạng thái truy cập và phiên đăng nhập cần thiết được lưu trong Cloudflare D1. Trước khi sử dụng chức năng trực tuyến, bạn phải xác nhận đã đọc và đồng ý với Điều khoản sử dụng và Chính sách quyền riêng tư. Hồ sơ kỹ thuật chỉ lưu hãng/model thiết bị và phiên bản Android/ứng dụng. JSON Clash of Clans, Player Tag, tên làng và tiến trình được xử lý, lưu trên điện thoại; ứng dụng không tải JSON làng lên máy chủ. Ứng dụng không bật Analytics, Crashlytics, Performance Monitoring hoặc theo dõi thao tác chi tiết trên từng màn hình. Chi tiết được mô tả trong <a href=\"/privacy\">Chính sách quyền riêng tư</a>.</p>\n\n    <h2>6. Quyền sở hữu và giới hạn sử dụng</h2>\n    <p>Mã nguồn và thiết kế riêng của COC-LIO thuộc về chủ dự án hoặc các bên cấp phép tương ứng. Tài sản của trò chơi và thư viện bên thứ ba vẫn thuộc chủ sở hữu của chúng. Bạn không được giả mạo COC-LIO là ứng dụng chính thức của Supercell hoặc dùng ứng dụng để thực hiện hành vi trái pháp luật.</p>\n\n    <h2>7. Tính sẵn sàng và giới hạn trách nhiệm</h2>\n    <p>Ứng dụng được cung cấp theo hiện trạng và có thể thay đổi, gián đoạn hoặc không tương thích với một số thiết bị/bản cập nhật trò chơi. Trong phạm vi pháp luật cho phép, chủ dự án không bảo đảm ứng dụng luôn không có lỗi hoặc dữ liệu hiển thị luôn chính xác tuyệt đối. Bạn chịu trách nhiệm kiểm tra thông tin quan trọng trong trò chơi trước khi đưa ra quyết định.</p>\n\n    <h2>8. Thay đổi điều khoản</h2>\n    <p>Điều khoản có thể được cập nhật khi ứng dụng thay đổi. Phiên bản mới được đăng trên trang này cùng ngày hiệu lực. Việc tiếp tục sử dụng sau khi thay đổi có hiệu lực đồng nghĩa với việc bạn chấp nhận điều khoản mới trong phạm vi pháp luật cho phép.</p>\n\n    <h2>9. Liên hệ</h2>\n    <p>Hỗ trợ và phản hồi: <a href=\"mailto:phunghuyhoahaikba@gmail.com\">phunghuyhoahaikba@gmail.com</a>.</p>\n    <p><a href=\"/\">Quay lại trang chủ AILIO · COC-LIO</a></p>\n  </main>\n  <footer><div class=\"wrap\">© 2026 AILIO · Dự án COC-LIO · <a href=\"/privacy\">Chính sách quyền riêng tư</a></div></footer>\n</body>\n</html>\n";
const PRIVACY_HTML = "<!doctype html>\n<html lang=\"vi\">\n<head>\n  <meta charset=\"utf-8\">\n  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n  <meta name=\"description\" content=\"Chính sách bảo vệ dữ liệu cá nhân và quyền riêng tư của AILIO đối với ứng dụng COC-LIO.\">\n  <meta name=\"theme-color\" content=\"#101827\">\n  <link rel=\"canonical\" href=\"https://coc-lio-auth-api.coc-lio-huyhoahaikba.workers.dev/privacy\">\n  <title>Chính sách quyền riêng tư — AILIO | COC-LIO</title>\n  <style>\n    :root{color-scheme:dark;--bg:#0b1220;--panel:#121e30;--line:#263b55;--text:#eef5ff;--muted:#b4c3d7;--cyan:#48e8e8}\n    *{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.75 system-ui,-apple-system,\"Segoe UI\",sans-serif}.wrap{width:min(860px,calc(100% - 32px));margin:auto}\n    header{padding:22px 0;border-bottom:1px solid var(--line)}header a,a{color:var(--cyan);text-decoration:none}header a:hover,a:hover{text-decoration:underline}.brand{font-weight:850;letter-spacing:.12em}\n    main{padding:34px 0 52px}h1{font-size:clamp(1.9rem,5vw,2.6rem);line-height:1.2;margin:12px 0 8px}h2{font-size:1.12rem;margin:26px 0 6px;color:#bdefff}p,li{color:var(--muted)}p{margin:8px 0}ul{padding-left:22px;margin:8px 0}.meta{color:#8fa8c5;font-size:.9rem}.callout{padding:14px 16px;border:1px solid var(--line);border-left:3px solid var(--cyan);border-radius:10px;background:var(--panel);margin:18px 0}\n    footer{border-top:1px solid var(--line);padding:20px 0 30px;color:var(--muted);font-size:.9rem}\n  </style>\n</head>\n<body>\n  <header><div class=\"wrap\"><a class=\"brand\" href=\"/\">AILIO</a> · <a href=\"/\">Trang chủ COC-LIO</a></div></header>\n  <main class=\"wrap\">\n    <p class=\"meta\">Có hiệu lực từ ngày 23 tháng 11 năm 2026 · Cập nhật lần cuối: 23 tháng 11 năm 2026</p>\n    <h1>Chính sách bảo vệ dữ liệu và quyền riêng tư</h1>\n    <p>Chính sách này giải thích cách dữ liệu được xử lý và bảo vệ khi bạn sử dụng ứng dụng Android COC-LIO do thương hiệu <strong>AILIO</strong> vận hành. AILIO là đầu mối tiếp nhận các yêu cầu và câu hỏi liên quan đến dữ liệu cá nhân.</p>\n    <div class=\"callout\">\n      AILIO · Liên hệ về dữ liệu cá nhân: <a href=\"mailto:phunghuyhoahaikba@gmail.com\">phunghuyhoahaikba@gmail.com</a>.\n    </div>\n\n    <h2>1. Dữ liệu được xử lý</h2>\n    <ul>\n      <li><strong>Hồ sơ tài khoản Google:</strong> UID, email, tên hiển thị, họ tên và ảnh hồ sơ theo thông tin Google, tên hiển thị bạn đặt, trạng thái xác minh email và nhà cung cấp đăng nhập.</li>\n      <li><strong>Thông tin duy trì tài khoản:</strong> số lần đăng nhập, số lần mở ứng dụng được ghi nhận khi đồng bộ hồ sơ, cùng các mốc tạo, cập nhật, mở ứng dụng và đăng nhập gần nhất.</li>\n      <li><strong>Thông tin kỹ thuật tối thiểu:</strong> hãng/model thiết bị, phiên bản Android và phiên bản ứng dụng để hỗ trợ nhận diện phiên và xử lý lỗi tương thích cơ bản.</li>\n      <li><strong>Dữ liệu làng:</strong> JSON, Player Tag, tên làng, công trình và tiến trình do bạn tự nhập; được phân tích và lưu cục bộ trên điện thoại.</li>\n    </ul>\n    <p>Đăng nhập Google được xác thực tại Cloudflare Worker; hồ sơ tài khoản, vai trò, trạng thái truy cập và phiên được lưu trong Cloudflare D1. Phiên bản hiện tại không tải JSON làng lên máy chủ và không cung cấp đồng bộ JSON đám mây.</p>\n\n    <h2>2. Mục đích sử dụng</h2>\n    <ul>\n      <li><strong>Xác thực:</strong> xác minh tài khoản Google để cung cấp chức năng đăng nhập.</li>\n      <li><strong>Quản lý tài khoản và bảo mật:</strong> duy trì hồ sơ, kiểm tra khả năng tương thích thiết bị/phiên bản, xác định loại kết nối để hỗ trợ chẩn đoán lỗi kết nối và bảo vệ quyền truy cập.</li>\n      <li><strong>Phân tích dữ liệu làng:</strong> xử lý JSON bạn tự nhập và lưu lịch sử trên thiết bị để hiển thị tiến trình.</li>\n    </ul>\n    <p>Ứng dụng không bật Analytics, Crashlytics, Performance Monitoring hoặc theo dõi thao tác chi tiết trên từng màn hình. Worker COC-LIO đã tắt Workers Logs/observability; ứng dụng và Worker không ghi IP vào hồ sơ tài khoản. Hạ tầng Cloudflare vẫn có thể xử lý metadata kết nối cần thiết để định tuyến và bảo vệ dịch vụ theo chính sách của nhà cung cấp.</p>\n\n    <h2>3. Lựa chọn xử lý dữ liệu</h2>\n    <p>Trước khi đăng nhập Google, bạn cần tích một ô xác nhận đã đọc và đồng ý với Điều khoản sử dụng và Chính sách quyền riêng tư. Trang chi tiết trong ứng dụng giải thích các trường hồ sơ tài khoản cần thiết. Không có các ô bật/tắt thu thập dữ liệu tùy chọn trong phiên bản hiện tại.</p>\n    <p>Ứng dụng dùng quyền Android thông thường <code>INTERNET</code> để kết nối dịch vụ; quyền này được Android tự cấp khi cài đặt, không làm hiện hộp thoại xin quyền. Ứng dụng không yêu cầu quyền vị trí, danh bạ, SMS hoặc lịch sử cuộc gọi. Hồ sơ COC-LIO không lưu IP, IMEI, số sê-ri, MAC, Android ID, vị trí GPS, kiến trúc CPU, múi giờ, độ phân giải hoặc trạng thái mạng.</p>\n    <p>Những bản JSON từng được đồng bộ từ phiên bản cũ (nếu có) không tự động bị xóa khi cập nhật ứng dụng. Bạn có thể liên hệ email hỗ trợ để yêu cầu kiểm tra và xử lý dữ liệu cũ thuộc tài khoản.</p>\n    <p>Thông tin hồ sơ cần thiết được xử lý bởi Google để xác thực danh tính và Cloudflare Worker/D1 để duy trì tài khoản, quyền truy cập và phiên đăng nhập. Dữ liệu không được bán hoặc chia sẻ cho bên khác để quảng cáo.</p>\n    <p>Tùy dịch vụ và vị trí máy chủ, dữ liệu tài khoản trực tuyến có thể được lưu trữ hoặc xử lý ngoài Việt Nam. Việc chuyển dữ liệu xuyên biên giới, nếu phát sinh, phải được thực hiện theo quy định pháp luật áp dụng.</p>\n\n    <h2>4. Lưu trữ và xóa dữ liệu</h2>\n    <p>JSON làng và lịch sử nhập được lưu trên thiết bị cho đến khi bạn xóa dữ liệu ứng dụng hoặc gỡ ứng dụng. Hồ sơ tài khoản trực tuyến được lưu trong thời gian cần thiết để cung cấp chức năng đăng nhập và quản lý tài khoản. Bạn có thể yêu cầu xem, chỉnh sửa hoặc xóa hồ sơ trực tuyến qua email hỗ trợ; các bản JSON cũ từng được đồng bộ (nếu có) cần được xử lý riêng.</p>\n\n    <h2>5. Quyền và trách nhiệm của bạn</h2>\n    <p>Bạn có quyền được biết, đồng ý hoặc từ chối và rút lại sự đồng ý; xem, chỉnh sửa hoặc yêu cầu chỉnh sửa; yêu cầu cung cấp, xóa hoặc hạn chế xử lý dữ liệu; phản đối việc xử lý và gửi khiếu nại theo quy định pháp luật.</p>\n    <p>Để thực hiện quyền, hãy gửi yêu cầu từ email liên quan đến tài khoản, nêu rõ nội dung cần xử lý. Yêu cầu sẽ được xác minh và giải quyết theo thời hạn pháp luật quy định. Bạn có trách nhiệm cung cấp thông tin chính xác, bảo vệ tài khoản và chỉ chia sẻ dữ liệu của người khác khi có quyền hoặc sự cho phép phù hợp.</p>\n\n    <h2>6. Bảo vệ dữ liệu và cập nhật chính sách</h2>\n    <p>COC-LIO áp dụng các biện pháp kỹ thuật và quản lý phù hợp để hạn chế truy cập trái phép, mất mát hoặc sử dụng dữ liệu sai mục đích. Không nhập mật khẩu, thông tin tài chính hoặc dữ liệu cá nhân nhạy cảm vào JSON hay các trường nội dung của ứng dụng.</p>\n    <p>Dữ liệu của trẻ em, nếu phát sinh, được xử lý theo điều kiện đồng ý của người đại diện và quy định pháp luật về bảo vệ trẻ em. Chính sách này sẽ được cập nhật khi cách xử lý dữ liệu thay đổi; phiên bản mới được đăng tại trang này cùng ngày cập nhật.</p>\n\n    <p><a href=\"/\">Quay lại trang chủ AILIO · COC-LIO</a></p>\n  </main>\n  <footer><div class=\"wrap\">© 2026 AILIO · Dự án COC-LIO · <a href=\"/terms\">Điều khoản sử dụng</a></div></footer>\n</body>\n</html>\n";

class HttpError extends Error {
  constructor(status, code, message) {
    super(message);
    this.status = status;
    this.code = code;
  }
}

export function hasRequiredAccountConsent(session) {
  return Number(session?.required_consent_version || 0) >= REQUIRED_CONSENT_VERSION;
}

function requireAccountConsent(session) {
  if (!hasRequiredAccountConsent(session)) {
    throw new HttpError(
      403,
      "consent_required",
      "Bạn cần chấp thuận thông báo dữ liệu trước khi sử dụng chức năng trực tuyến."
    );
  }
}


function htmlResponse(html) {
  return new Response(html, {
    status: 200,
    headers: {
      "Content-Type": "text/html; charset=utf-8",
      "Cache-Control": "no-store",
      "X-Content-Type-Options": "nosniff",
      "X-Frame-Options": "DENY",
      "Referrer-Policy": "strict-origin-when-cross-origin",
      "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
    }
  });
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
  return {
    deviceManufacturer: textField(value.deviceManufacturer, 80),
    deviceModel: textField(value.deviceModel, 100),
    androidVersion: textField(value.androidVersion, 40),
    appVersionName: textField(value.appVersionName, 40)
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
  if (claims.azp && env.GOOGLE_ALLOWED_AZP) {
    const allowedParties = new Set(
      String(env.GOOGLE_ALLOWED_AZP).split(",").map(value => value.trim()).filter(Boolean)
    );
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
  requireAccountConsent(session);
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
    isOnline: row.is_online === 1 || row.is_online === true,
    firstOpenedAt: Number(row.first_opened_at || 0) * 1000,
    lastOpenedAt: Number(row.last_opened_at || 0) * 1000,
    appOpenCount: Number(row.app_open_count || 0),
    deviceManufacturer: device.deviceManufacturer || "",
    deviceModel: device.deviceModel || "",
    androidVersion: device.androidVersion || "",
    appVersionName: device.appVersionName || "",
    accountDisabled: row.status !== "ACTIVE",
    signedInAt: Number(signIn.signedInAt || 0) * 1000,
    deviceLabel: signIn.deviceLabel || ""
  };
}

async function listAdminAccounts(request, env, session) {
  requireOwner(session);
  requireAccountConsent(session);
  const now = Math.floor(Date.now() / 1000);
  const result = await env.DB.prepare(
    "SELECT users.id, users.email, users.preferred_name, users.display_name, users.photo_url, users.email_verified, users.role, users.status, " +
    "users.sign_in_count, users.created_at, users.updated_at, users.last_login_at, users.first_opened_at, users.last_opened_at, users.app_open_count, " +
    "users.device_info_json, users.last_sign_in_details_json, " +
    "EXISTS(SELECT 1 FROM sessions s WHERE s.user_id = users.id AND s.revoked_at IS NULL AND s.expires_at > ? AND s.last_seen_at >= ?) AS is_online " +
    "FROM users ORDER BY users.role DESC, users.last_login_at DESC"
  ).bind(now, now - 600).all();
  return { accounts: (result.results || []).map(mapAdminAccount) };
}

async function updateAdminAccount(request, env, session, userId) {
  requireOwner(session);
  requireAccountConsent(session);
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
  requireAccountConsent(session);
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
      if (request.method === "GET" && path === "/") {
        return Response.redirect(new URL("/terms", request.url), 302);
      }
      if (request.method === "GET" && path === "/terms") {
        return htmlResponse(TERMS_HTML);
      }
      if (request.method === "GET" && path === "/privacy") {
        return htmlResponse(PRIVACY_HTML);
      }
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
