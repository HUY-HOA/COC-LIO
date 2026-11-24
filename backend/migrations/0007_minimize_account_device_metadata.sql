-- Remove device fingerprint fields collected by older COC-LIO builds.
-- Keep only the four fields disclosed by the current Privacy Policy.
UPDATE users
SET device_info_json = CASE
  WHEN json_valid(device_info_json) THEN json_object(
    'deviceManufacturer', COALESCE(json_extract(device_info_json, '$.deviceManufacturer'), ''),
    'deviceModel', COALESCE(json_extract(device_info_json, '$.deviceModel'), ''),
    'androidVersion', COALESCE(json_extract(device_info_json, '$.androidVersion'), ''),
    'appVersionName', COALESCE(json_extract(device_info_json, '$.appVersionName'), '')
  )
  ELSE '{}'
END;
