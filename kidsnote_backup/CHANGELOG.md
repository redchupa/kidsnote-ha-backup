# Changelog

## 0.7.3

- **반별 공지도 백업합니다.** 지금까지는 원 전체 공지만 받아서, 특정 반을 대상으로 올린 공지가 빠졌습니다. 이제 아이가 속한 반마다 반 공지도 함께 받습니다. 업데이트 후 다음 백업에서 그동안 빠졌던 반별 공지가 채워집니다.

## 0.7.2

- **키즈노트 서버 보호 강화.** 요청 간격(API 1초, 사진·첨부 2초)을 더 낮게 설정할 수 없도록 고정하고, 모든 요청이 HTTP 세션 단계에서 간격을 지키도록 바꿨습니다. 백업 속도와 동작은 이전과 같습니다.
- 라이선스를 RSAL-1.0(비상업 사용, 서버 보호 로직 유지 의무, AI 학습 금지)으로 변경했습니다. 0.7.1 이하 버전은 기존 MIT 라이선스가 그대로 적용됩니다.
- AI 코딩 도구용 안내 파일(AGENTS.md 등)을 추가했습니다.

## 0.7.1

- 구성 화면에서 설명이 비어 있던 항목(비밀번호, 앨범·공지·식단 백업)에 무엇을 하는지 설명을 추가했습니다.

## 0.7.0

- **네트워크 포트(직접 접속) 추가.** 구성 → 네트워크에 `Web interface (Not required for Ingress)` 포트가 생겼습니다(기본 **28099**). 사이드바(Ingress)는 그대로 동작합니다.
- **직접 접속은 비밀번호가 있어야 열립니다.** 이 포트는 Home Assistant 로그인을 거치지 않기 때문에 `web_password`(8자 이상)를 정하기 전에는 안내 페이지만 보입니다. 브라우저 로그인 창에서 비밀번호를 넣으면 열리고, 아이디 칸은 아무거나 넣으면 됩니다.
- 직접 접속은 **보기 전용**입니다. 설정 저장, 지금 동기화, 메모·확인 체크는 사이드바에서만 됩니다.
- 같은 주소에서 비밀번호를 10번 틀리면 15분 동안 막습니다.
- 포트가 필요 없으면 구성 → 네트워크에서 포트 칸을 비우면 닫힙니다.

## 0.6.0

Lighter traffic to Kidsnote's servers for large numbers of installations:

- **Restarts keep the schedule.** App updates and Home Assistant reboots no longer start a sync within two minutes. If the last completed sync is recent, the next run waits for its regular slot; an overdue run starts at a random time 1–30 minutes after startup. A failed or stopped run is still retried within 1–30 minutes.
- **Old records are not re-requested weekly.** Only records from the last 30 days are re-checked once a week; older records are fetched again only when their edit time or comment count in the list changes.
- **Past months are fetched once.** Schedule and temperature months that ended more than two months ago are skipped after a successful fetch (tracked in `_fetched_months.json`).
- **Minimum interval of 6 hours.** `interval_hours` below 6 runs every 6 hours, with a log message.
- **지금 동기화** is available 15 minutes after the previous sync finishes.

Mobile and tests:

- Larger touch targets on phones (통계분석 확인함 checks, report and date links, calendar "전체 보기" links, view switches) and larger chart labels.
- Added server-load, security (admin-only Ingress on every endpoint, path traversal, input validation, headers, no markup injection) and mobile regression tests.

## 0.5.10

- 통계분석 no longer uses a report's last-edit time as its upload time, so a report corrected days later is not flagged as a late upload.
- The monthly 받기 buttons re-check the sync state right before downloading; if a sync started while the dialog was open, they show a message instead of saving a failed download.
- Switching children quickly in the 💾 백업 dialog can no longer show another child's months.
- Home notes can't be saved for future dates; the ZIP file name again replaces backslashes in a child's name.
- Remaining "백업" wording for syncing changed to "동기화".

## 0.5.9

- Renamed **지금 백업** to **지금 동기화** and its settings section to **동기화**, so it isn't confused with the **💾 백업** download button. Its states, toasts and server messages use the same wording.
- Moved the 동기화 section to the bottom of **⚙ 설정**, since syncing already runs once a day.

## 0.5.8

- Renamed the header button and its dialog from **백업·사진 받기** to **💾 백업**, so it doesn't suggest that only photos (and not videos) are backed up.
- Wait messages now say photos and videos (사진·영상) can be downloaded once the backup finishes.

## 0.5.7

- **💾 백업·사진 받기** now opens only after the first full backup has finished and while no backup is running; otherwise it is dimmed and explains why. The server refuses monthly ZIP downloads in the same cases (HTTP 409), so a ZIP never misses files that are still downloading. After a partial run that follows a successful backup, downloads stay available with a note.
- Moved **지금 백업** from the header into **⚙ 설정**, with a short note that backups already run once a day.
- Toast messages now appear above open dialogs instead of behind their backdrop.

## 0.5.6

- The 💾 백업·사진 받기 dialog now shows monthly photo/video downloads first; the folder-location guide moved below. The dialog title matches the button.

## 0.5.5

- Merged the two download entry points into one: the header button is now **💾 백업·사진 받기** and opens the same dialog (folder location, usage, monthly photo/video ZIPs). The separate "📦 사진·영상 월별로 받기" button in the 알림장/앨범 lists was removed.
- The header button remembers the child you were viewing and shows that child's months first.
- View toggles (🎬 동영상만 보기, 완료 숨기기, 확인한 알림장도 보기) are now on/off switches instead of small square checkboxes. Checklists (준비물, 확인) keep their checkboxes.

## 0.5.4

- Fixed the 💾 백업 파일 copy button when Home Assistant is opened over plain HTTP (for example a LAN IP), where browsers block the Clipboard API.
- The folder address now uses the address Home Assistant was opened with (LAN IP or `.local` name) and the `addon_configs` share, with a separate Mac `smb://` address. Remote addresses show a hint to use the Home Assistant LAN IP instead.
- Samba steps now include setting a username and password in the Samba share app's configuration and signing in with that account.
- Centered the storage usage tiles and kept long numbers on one line.

## 0.5.3

- Added a **💾 백업 파일** (backup files) button to the archive:
  - Shows this installation's exact backup folder path (from the add-on hostname) with a copy button, Samba steps for Windows and Mac, and why the folder isn't visible in Home Assistant's Media or File editor.
  - Shows photo, video and other file counts, used size and free space (scan cached for 10 minutes).
  - Lists each child's photos and videos by month and downloads a month as one original-quality ZIP, named `날짜_앨범/알림장_원래이름` so files stay in date order.
- Monthly ZIPs are streamed in 1 MB chunks without temp files, and ZIP64 is used only for files over 4 GB so built-in unzip tools on Windows and macOS can open them.
- Added a "📦 사진·영상 월별로 받기" shortcut to the 알림장 and 앨범 tabs.

## 0.5.2

- Reorganized the 통계분석 tab in the order parents use it: summary cards (tap to jump), 하원 후 기록, 아이 컨디션 변화, 한 번 더 살펴볼 알림장 (upload-time chart folded inside), 사진이 뜸했던 기간, 알림장 문장 살펴보기 (folded).
- Moved the guide (how to use the tab, drop-off/pickup checks, talking with teachers, CCTV viewing, getting help) to the bottom, folded by default, with polished wording.
- Softer, teacher-respectful wording throughout; per-teacher report counts and author names are no longer shown or returned.
- Reviewed reports are hidden by default (toggle to show them); deleting a home note asks for a second tap instead of a browser dialog that some app webviews block.
- "전체" now analyzes every report (only near-duplicate comparison is limited to the latest 400), pair comparison is about 4x faster, and results are cached until backup files change.

## 0.5.1

- 통계분석 tab additions:
  - **생활기록 변화**: weekly count of not-so-good life records (mood, health, meals, naps, bowel, temperature), highlighting weeks at least twice the usual.
  - **사진 공백**: weekday stretches with no photo in albums or reports, longer than usual (at least 5 weekdays).
  - **하원 후 기록**: dated home notes with quick checks (bruise/injury, mood, sleep, meals, fear, refusing drop-off, sick) and a memo; a report shows the same day's home note.
  - **확인함** checks on reports flagged for upload time, with a toggle to hide reviewed ones (no notifications).
- Fixed the 0.5.0 container build by including `stats.py` in the Docker build context.

## 0.5.0

- Added a **통계분석** (statistics) tab to the archive viewer for spotting reports worth a second look:
  - Upload-time histogram by daycare band (before care, drop-off, core care 09–16, extended/integrated care 16–19:30, after hours), with each child's usual upload time.
  - A filterable list of reports uploaded far from the usual time, during extended/integrated care or outside care hours, or 2+ days after the date they describe.
  - Identical-sentence and near-duplicate report detection (child names normalized), with repetition rate and length-uniformity indicators. It does not claim to tell human from AI writing.
  - Parent guidance: drop-off and after-pickup body/behaviour checks, how to request daycare CCTV viewing (60-day retention, 10-day reply), and where to report suspected abuse (112).
- `통계분석` can be chosen as the default start tab.

## 0.4.9

- Restored `interval_hours: 24` and the 7 `include_*: true` backup toggles to default `options` so they visibly show as enabled (ON) in the Home Assistant configuration UI, while keeping genuinely unused optional fields (`session_cookie`, `notify_ha`) folded under optional options.

## 0.4.8

- Moved all optional scalar settings (`session_cookie`, `interval_hours`, `include_*`, `notify_ha`) into Home Assistant's native "Show unused optional configuration options" section, keeping default backup behavior (`interval_hours: 24`, all collections enabled) automatically applied when unset.

## 0.4.7

- Improved the `interval_hours` configuration description (Korean & English) to clearly explain why a random 0–30 minute spread is added after each backup interval.

## 0.4.6

- Reordered `child_ids` ahead of `session_cookie` in the configuration schema so the optional session cookie field appears below child IDs.

## 0.4.5

- Moved `session_cookie` and `notify_ha` out of default `options` (kept in `schema` as optional) so Home Assistant neatly folds them into the native "Show unused optional configuration options" section while preserving existing user values.

## 0.4.4

- Added `[필수]` / `[선택]` (`[Required]` / `[Optional]`) prefixes to all configuration option labels so users can tell required login fields apart from optional settings at a glance.

## 0.4.3

- Fixed an edge-case `IndexError` in monthly schedule/temperature backups if the earliest report date is ahead of the local clock.
- Fixed checkpoint completeness verification for `temperatures` records (which do not use `note.txt` or `_comments`).
- Fixed `note.txt` text extraction for medication requests so `symptom` is written even when `report` is a nested teacher-report object.
- Skipped unnecessary 60-day document scanning (`make_board`) when browsing past months in the calendar tab.

## 0.4.2

- Clarified in the app configuration labels that `session_cookie` (2FA/social login only) and `child_ids` are optional, and noted automatic session cookie issuance/renewal for standard username/password logins.

## 0.4.1

- Shortened restart startup stagger from up to 30 minutes to 10–120 seconds (keeping the 0–30 minute spread for recurring 24-hour intervals).
- Updated the initial backup notice with a more realistic 2–5+ hour estimate for multi-year archives under standard pacing.
- Gracefully handled unavailable optional menus (schedules, medications, return-home, temperatures returning HTTP 403/404 or empty) without recording errors, and showed a clear empty-state explanation in the web UI.

## 0.4.0

- Added backup and viewer support (with new tabs and calendar integration) for 4 additional Kidsnote menus, all filtered from the earliest report date onward:
  - **일정표 (Schedules)** (`/service/schedule`)
  - **투약의뢰서 (Medication requests)** (`/service/medication`)
  - **귀가동의서 (Return-home consents)** (`/service/return-home`)
  - **체온기록 (Temperature logs)** (`/service/temperature/child`)
- Fixed catalog slowness / timeouts on large notice archives by lazily extracting PDF/HWP/DOCX text only when a search query is entered, and expanded the document text cache.
- Clarified progress logs when date filtering (`since`) is active on center collections.
- Restored standard server-friendly request pacing (`1s` API / `2s` media) after live verification.

## 0.3.13

- Temporarily reduced request pacing intervals (`0.1s`) for faster end-to-end backup testing (while keeping HTTP 429/503 cooldown protection active).

## 0.3.12

- Started the very first backup within 5–30 seconds after installation instead of waiting up to 30 minutes, while keeping the full 0–30 minute startup stagger for subsequent restarts after the initial backup succeeds.

## 0.3.11

- Added resumable backup checkpointing (`checkpoint.json`) so stopping and restarting the app mid-backup skips already completed stages and verified local records, resumes right where it stopped without missing any data, and starts within seconds instead of waiting for a full startup stagger.

## 0.3.10

- Fixed misleading progress counts like `25/1 (100%)` caused by Kidsnote endpoints whose `count` field is smaller than the actual number of records, and localized collection progress logs into clear Korean (`알림장`, `앨범`, `공지`, `식단`).

## 0.3.9

- Displayed the scheduled KST start time for the initial backup stagger in both the app logs and the web UI status bar / toast.

## 0.3.8

- Logged an initial backup notice and rough estimated duration range (from each collection's total `count`) plus live measured remaining time (ETA) in both the app logs and web UI header so users know how long the first backup will take.

## 0.3.7

- Added the Kidsnote child ID lookup URL (`https://www.kidsnote.com/api/v1/me/children/`) and JSON example directly to the `child_ids` configuration description (Korean & English).

## 0.3.6

- Kept the manual "지금 백업" button inactive until the first backup completes, and showed an immediate status toast when clicked while a backup is in progress or waiting for the initial run.

## 0.3.5

- Added detailed per-collection backup logs (start/finish, fetched, saved, unchanged, skipped-older, elapsed time, and detected center count) and live phase/count progress in the web UI header.
- Expanded center ID extraction to support dict enrollments, top-level center fields, and fallback recovery from report metadata, logging a warning if no center ID is found.
- Preserved earliest report dates even when previously backed-up reports are skipped as unchanged on restart.

## 0.3.4

- Limited center notice and menu backups to dates on or after the earliest report date of the enrolled children, skipping pre-enrollment records and stopping pagination early.

## 0.3.3

- Hardened viewer and scheduler concurrency, security, and edge cases:
  - Restored saved server cooldown before starting the viewer server and blocked duplicate manual backup triggers while a wake request is pending.
  - Made UI settings updates atomic under the state lock, enforced JSON content type on all POST endpoints, and capped POST body size to 16 KB.
  - Filtered report-sourced calendar events by selected child owner and normalized uppercase media extensions during delivery.
  - Ensured temporary ZIP buffers are always closed on error and validated cached client settings against allowlists.

## 0.3.2

- Fixed overly rounded corners (`999px`) in the Cute theme clipping video player controls, gallery photos, document previews, calendar day cards, and theme cards by introducing a dedicated `--radius-media` token (`1rem`).

## 0.3.1

- Added a "🎬 동영상만 보기" (videos only) checkbox filter to reports, albums, and notices, plus a video badge on cards containing video attachments.

## 0.3.0

- Added a settings modal (⚙) to customize the archive title, choose from 7 themes (System Auto, White, Black, Blue, Ivory, Cute, Futuristic), and select the default landing tab, synced across devices.
- Upgraded the calendar tab to show dated events alongside archived reports, albums, menus, and notices per day with category indicators and a child filter.
- Added a persistent checklist for supply requests with a remaining count and hide-completed toggle.
- Added an in-app photo lightbox with keyboard and touch-swipe navigation, one-click ZIP download for all post attachments, and print/PDF styling.
- Indexed attached document text (PDF, HWP, HWPX, PPTX, DOCX) in archive search.
- Added a manual "Back up now" trigger with live progress status (respecting server cooldowns) and optional Home Assistant `kidsnote_backup_completed` event notifications (`notify_ha`).

## 0.2.7

- Replaced the logo shown on the Home Assistant app page.

## 0.2.6

- Added the Kidsnote HA Backup icon and logo to the Home Assistant app store and app page.
- Changed the Home Assistant app stage to stable.

## 0.2.5

- Pace all login, API and attachment requests. Wait at least one second after API requests and two seconds after attachment requests, including retries.
- Pause after HTTP 429 or 503, honor Retry-After, and keep the cooldown across restarts.
- Spread backup start times and avoid repeated detail and comment requests for recently checked, unchanged older records.

## 0.2.4

- Fixed pagination for Kidsnote reports, albums, notices, menus and comments.
- Increased the number of requests the archive viewer can handle concurrently.

## 0.2.3

- Fixed the child ID input so the Home Assistant configuration form submits a list.
- Preserved support for existing numeric lists and documented the YAML syntax.

## 0.2.2

- Renamed the app and sidebar entry to Kidsnote HA Backup and moved the GitHub address to redchupa/kidsnote-ha-backup.
- Existing installations can update from their currently registered repository to keep using their archive.

## 0.2.1

- Added a numeric child ID example and step-by-step instructions for copying the Kidsnote session cookie.
- Displayed child IDs alongside names in the archive filter.

## 0.2.0

- Added a private in-app archive with search, date and child filters, and readable report details, comments and attachments.
- Added local supply requests and a calendar sourced from backed-up posts, teacher comments and readable PDF, HWP, HWPX, PPTX and DOCX files.
- Included locally downloadable comment attachments in subsequent backup runs.

## 0.1.0

- Initial Home Assistant app for recurring local Kidsnote backups.
- Includes multiple children, report details, comments, media, albums, notices, and menus.
- Reuses completed downloads, refreshes record metadata, and reports partial runs.
