# Body backend configuration

**English** | [中文](CONFIGURATION.zh-CN.md)

The two Body Kconfig options default to empty. Set them in the git-ignored
`firmware/sdkconfig.defaults.local`, or through `idf.py menuconfig`:

```text
CONFIG_STACKCHAN_BODY_SERVER_URL="https://body.example.com"
CONFIG_STACKCHAN_BODY_DEVICE_TOKEN="replace-with-long-random-device-token"
CONFIG_MBEDTLS_CERTIFICATE_BUNDLE=y
```

The backend origin must be `https://<hostname>` on port 443, without a path,
query, userinfo or explicit port. Use a certificate valid for that hostname.
Replace the example values locally. Use a distinct random token for each device,
separate from credentials used by other services.

## Authentication boundary

The control WebSocket at `/device/ws` sends `Authorization: Bearer <token>`.
Audio downloads use `/audio/...` on the same origin. They send Host and, when
resuming, Range headers, but do not send the device Bearer token. The backend
must implement appropriate access control for audio, for example unpredictable,
short-lived signed URLs, and must keep these URLs out of public logs. Backend
implementation and enforcement are outside this source package.

Photo uploads use `POST /device/photo/<photo_id>` on the same origin and **do**
send the device Bearer token, because the image is bound to one photo job. The
backend decides which photos a job may return and should rate-limit or require
approval for capture if the deployment needs it.

## Credential handling

The token is compiled into the firmware image. Keep local configuration, generated
`sdkconfig`/`sdkconfig.h`, build directories, firmware and diagnostic logs private.
Gitignore is an aid, not a release-packaging boundary. A public binary should use
empty credentials and an appropriate runtime provisioning mechanism; that
provisioning mechanism is not implemented by this patch.

If a live credential has been disclosed, revoke or rotate it on the server.
Removing it from a later package does not invalidate copies already distributed.

## Logging and checks

Connection messages added by the Body/TLS patch omit hostnames and IP addresses.
Review logs from the rest of the firmware before sharing them.

```bash
python3 pre_release_scan.py /path/to/release.zip
python3 pre_release_scan.py /path/to/source --bin /path/to/firmware.bin
python3 pre_release_scan.py /path/to/release.zip --denylist /private/path/denylist.txt
```

A denylist has one exact private value per line; blank lines and lines beginning
with `#` are ignored. Keep it outside the release. Alternatively, use the local
`STACKCHAN_LEAK_STRINGS` environment variable with comma-separated values. With
neither supplied, only generic checks run. Never paste secret values into public
commands, issues or CI logs. Scan findings print locations/types, not values.
