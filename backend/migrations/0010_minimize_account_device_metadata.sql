-- Keep only the four device/account-support fields disclosed in the COC-LIO privacy policy.
-- Existing device fingerprint fields are removed from stored account profiles.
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
