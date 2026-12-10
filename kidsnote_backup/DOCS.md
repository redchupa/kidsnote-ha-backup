# Kidsnote HA Backup

## 설정

1. 앱의 **구성** 탭에서 키즈노트 아이디와 비밀번호를 입력하고 저장합니다. 이 방법으로 로그인할 수 있으면 **세션 쿠키**는 비워두세요. 앱에서 로그인 세션이 만료되면 아이디와 비밀번호로 다시 로그인합니다.
2. 키즈노트 계정에 **2단계 인증**이 켜져 있다면 아래의 [세션 쿠키 넣기](#세션-쿠키-넣기) 순서를 따라 쿠키 값을 저장합니다.
3. 앱을 시작합니다. 부팅 후에도 실행하려면 **부팅 시 시작**을 사용합니다. 첫 백업은 시작한 뒤 30초 안에 시작합니다. 그 뒤로는 앱을 업데이트하거나 다시 시작해도 정해진 주기를 지키며, 예정 시각이 지났으면 여러 설치에서 요청이 몰리지 않도록 1~30분 사이에 무작위로 시작합니다. 직전 동기화가 실패했거나 중간에 멈췄다면 재시작 후 1~30분 안에 다시 시도합니다.

| 구성 항목 | 기본 동작 |
| --- | --- |
| `child_ids` | 비워두면 계정에 연결된 모든 자녀를 백업합니다. 특정 자녀만 백업하려면 아래의 [자녀 ID 확인하기](#자녀-id-확인하기)를 참고하세요. |
| `interval_hours` | 백업이 끝나면 설정한 시간(기본 24시간)에 최대 30분을 더해 기다립니다. 6~168시간으로 변경할 수 있으며, 6보다 작게 적으면 키즈노트 서버 보호를 위해 6시간으로 실행합니다. **⚙ 설정 → 지금 동기화**는 직전 동기화가 끝나고 15분이 지나야 다시 쓸 수 있습니다. |
| `include_albums` | 자녀별 앨범을 저장합니다. |
| `include_notices`, `include_menus` | 백업 대상 자녀의 소속 기관별 공지 및 식단을 저장합니다. |

### 자녀 ID 확인하기

자녀 ID는 키즈노트가 자녀마다 부여한 숫자입니다. 예를 들어 ID가 `1234567`이라면 **백업할 자녀 ID (숫자)** 칸에 `1234567`을 입력하고 **Enter**를 눌러 목록에 추가하세요.

이전 버전에서 숫자 칸만 보이거나 **Invalid list** 오류가 나면, 앱의 **구성 → ⋮ → YAML로 편집**에서 `child_ids` 한 줄을 아래 형식으로 바꾸고 저장하세요.

```yaml
child_ids: [1234567]
```

한 명을 선택할 때도 대괄호가 필요합니다. 여러 명이면 `child_ids: [1234567, 7890123]`, 모든 자녀를 백업하려면 `child_ids: []`로 저장합니다.

**백업을 시작하기 전**에는 PC 브라우저에서 키즈노트에 로그인하고, 같은 브라우저의 새 탭에서 자녀 ID 확인 페이지를 엽니다. [내 자녀 ID 확인 페이지](https://www.kidsnote.com/api/v1/me/children/)

가상의 자녀 한 명을 예로 들면, 응답의 구조는 아래와 같습니다.

```json
{
  "count": 1,
  "results": [
    {
      "id": 1234567,
      "name": "예시 자녀",
      "picture": { "id": 9876543 },
      "parent": { "id": 2345678 },
      "enrollment": [{ "id": 3456789, "center_id": 4567890 }]
    }
  ]
}
```

이 예시에서 입력할 숫자는 **`1234567`**입니다. `results` 안에서 자녀 이름을 찾고, 그 이름과 같은 깊이에 있는 `id`를 복사하세요. `picture`, `parent`, `enrollment` 안의 숫자는 각각 사진, 부모, 등록 정보에 해당합니다.

**백업한 뒤**에는 Home Assistant의 **웹 UI 열기 → 알림장 → 자녀**에서 이름 옆 ID를 볼 수 있습니다.

### 세션 쿠키 넣기

PC의 Chrome 또는 Edge에서 진행합니다.

1. 평소처럼 아이디, 비밀번호, 인증번호를 입력해 로그인합니다. [키즈노트 웹 로그인](https://www.kidsnote.com/kr/login)
2. 로그인한 화면에서 `F12`를 누르거나, 페이지의 빈 곳을 우클릭해 **검사**를 선택합니다. 화면 옆이나 아래에 브라우저의 개발자 도구가 열립니다.
3. 개발자 도구의 **애플리케이션(Application)** 탭을 엽니다. 탭이 보이지 않으면 탭 줄 끝의 **»** 또는 **+** 메뉴를 확인하세요. 왼쪽에서 **저장소(Storage) → 쿠키(Cookies) → https://www.kidsnote.com**을 선택합니다.
4. 표의 **이름(Name)** 열에서 `sessionid` 행을 찾습니다. 해당 행의 **값(Value)** 칸을 두 번 클릭하고 전체 값을 선택해 복사한 뒤 `Esc`를 누릅니다. [Chrome 쿠키 화면 안내](https://developer.chrome.com/docs/devtools/application/cookies/)
5. Home Assistant의 **Kidsnote HA Backup → 구성 → 키즈노트 세션 쿠키 (sessionid)**에 복사한 값만 붙여넣고 저장합니다. 앱을 시작하세요. 이미 실행 중이거나 쿠키가 만료되어 새 값을 저장했다면 앱을 재시작합니다.

세션 쿠키는 로그인 정보이므로 본인의 Home Assistant 앱 구성에만 입력하세요.

## 보관함

앱 정보에서 **웹 UI 열기**를 누릅니다. 홈 화면에서 알림장, 앨범, 공지, 식단을 보고 자녀·기관 및 월별로 좁힐 수 있습니다. 검색은 제목·본문·댓글을 대상으로 합니다. 글 상세에서 생활 기록, 댓글, 사진·영상, 첨부 파일을 확인할 수 있습니다. 보관함을 열려면 관리자 계정과 Home Assistant Supervisor 2026.11.0 이상이 필요합니다.

- **준비물**은 최근 30일의 선생님 요청을 원문에서 찾아 보여줍니다.
- **달력**은 최근 60일의 알림장과 공지에서 날짜를 찾아 오늘부터 60일 앞까지 표시합니다. 각 일정과 요청에서 백업된 원문을 열 수 있습니다.
- **통계분석**은 선택한 기간(30일~전체)의 알림장 업로드 시각 분포, 평소와 다른 시간대·연장/통합보육·보육시간 외·늦은 업로드 알림장, 반복 문장과 거의 같은 알림장을 보여줍니다. 업로드 시각은 키즈노트가 기록한 작성 시각이며, 학대 여부를 판정하지 않는 참고 지표입니다. 주별 생활기록 변화(기분·건강·식사·낮잠 등)와 사진이 오래 올라오지 않은 기간도 보여주며, 확인한 알림장은 '확인함'으로 체크할 수 있습니다. '하원 후 기록'에 날짜별 체크 항목과 메모를 남기면 같은 날 알림장에서 함께 볼 수 있습니다(`home_notes.json`에 저장). 등·하원 체크 방법과 CCTV 열람 신청 방법도 함께 안내합니다.
- PDF, HWP, HWPX, PPTX, DOCX 첨부문서의 읽을 수 있는 텍스트는 글 상세에 표시되고 준비물·일정 탐지에도 쓰입니다. 이미지로만 스캔된 문서, 잠긴 문서, 20MB 초과 문서는 원본 파일로 보관됩니다. 단어나 날짜만으로 자동 탐지하기 어려운 내용은 원문에서 확인할 수 있습니다.

## 저장 위치와 파일 복사

앱 컨테이너의 `/config/backup`에 저장합니다. Home Assistant의 미디어 메뉴나 파일 에디터에서는 이 폴더가 보이지 않습니다. PC에서 파일을 열려면 Home Assistant에 **Samba share** 앱을 설치하고, 앱의 **구성** 탭에서 사용자 이름과 비밀번호를 정한 뒤 시작합니다. Windows 파일 탐색기 주소창에 `\\<Home Assistant IP>\addon_configs\<저장소-ID>_kidsnote_backup\backup`(예: `\\192.168.1.118\addon_configs\ecc229a5_kidsnote_backup\backup`)을 넣고, 로그인 창에는 Samba share 구성에서 정한 사용자 이름과 비밀번호를 입력합니다(Home Assistant 로그인 계정과 다릅니다). Mac은 Finder의 **이동 → 서버에 연결**에 `smb://<Home Assistant IP>/addon_configs`를 넣습니다. Samba share 버전에 따라 공유 이름이 `app_configs`일 수 있습니다.

첫 백업이 끝난 뒤(동기화가 진행 중이 아닐 때) 보관함 화면 위쪽의 **💾 백업** 버튼을 누르면 지금 접속한 Home Assistant 주소로 만든 이 설치의 실제 폴더 주소(복사 버튼 포함), 저장된 사진·영상 수와 용량, 남은 공간을 볼 수 있습니다. 같은 창에서 아이별·월별로 사진·영상을 원본 그대로 ZIP으로 받을 수 있습니다. 파일 이름은 `날짜_앨범/알림장_원래이름` 형식이라 받은 뒤에도 날짜순으로 정리됩니다. Home Assistant의 미디어 메뉴나 파일 에디터에서는 이 폴더가 보이지 않습니다.

```text
backup/
  status.json
  children/<자녀-ID>/reports/<글-ID>/
  children/<자녀-ID>/albums/<앨범-ID>/
  centers/<기관-ID>/notices/<공지-ID>/
  centers/<기관-ID>/menus/<날짜>_<식단-ID>/
```

- 각 글의 `note.txt`에는 제목과 본문이 들어갑니다. `meta.json`에는 상세 기록, 댓글, 로컬 첨부 파일 이름이 들어갑니다. 공지나 앨범의 댓글 API가 제공되지 않으면 `_comments`는 `null`입니다.
- 매번 목록을 조회합니다. 수정 시각과 댓글 수가 같고 로컬 첨부가 모두 있는 기록은 상세·댓글 조회를 건너뜁니다. 최근 30일 안의 기록만 일주일에 한 번 다시 확인하고, 그보다 오래된 기록은 목록의 수정 시각과 댓글 수가 바뀔 때만 다시 받습니다. 일정표와 체온기록은 두 달 이상 지난 달을 한 번 받으면 다시 요청하지 않습니다. 이미 내려받은 동일 첨부 파일은 다시 받지 않습니다. 키즈노트에서 사라진 기록과 기존 첨부는 로컬에 보존합니다.
- 설치마다 한 번에 하나씩 요청합니다. 로그인과 API 요청 후에는 최소 1초, 사진·영상 등 첨부 요청 후에는 최소 2초를 기다립니다. 재시도와 다운로드가 다른 주소로 연결되는 경우에도 같은 제한이 적용됩니다.
- HTTP 429 또는 503을 받으면 백업을 멈춥니다. 최소 1시간과 서버가 보낸 `Retry-After` 중 더 긴 시간에 최대 5분을 더해 기다린 뒤 다시 시도합니다. 앱을 재시작해도 이 대기 시간은 유지됩니다.
- `status.json`의 `state`가 `partial`이면 일부 기록이나 첨부에 실패했다는 뜻입니다. 남은 기록은 계속 처리하고 다음 실행에서 다시 시도합니다. 세부 원인은 앱의 로그에 기록됩니다.
- 사진과 영상은 원본 크기로 저장되므로 첫 백업이 오래 걸리거나 저장 공간을 많이 사용할 수 있습니다. 앱 데이터가 포함되는 Home Assistant 백업은 설정한 백업 저장 위치로 전송될 수 있습니다. 백업 폴더, Samba 공유, Home Assistant 백업 파일에는 가족의 개인 데이터가 들어가므로 접근 권한을 제한하세요.

## 라이선스 및 면책

이 앱은 키즈노트나 Home Assistant와 공식 제휴하지 않은 독립 프로젝트이며, 키즈노트의 비공식 웹 API를 사용합니다. 사용자는 키즈노트 이용약관과 데이터 접근 권한을 준수하고 백업 결과를 확인할 책임이 있습니다.

앱은 RSAL-1.0 라이선스에 따라 현 상태 그대로 제공됩니다. 적용 법률이 허용하는 범위에서 개발자와 저작권자는 명시적·묵시적 보증을 제공하지 않으며, 앱 사용으로 발생한 데이터 손실, 서비스 중단 또는 기타 손해에 대해 책임을 지지 않습니다. [라이선스 원문](https://github.com/redchupa/kidsnote-ha-backup/blob/main/LICENSE)

## English

Open **Configuration**, enter your Kidsnote username and password, save, and start the app. For two-step verification, sign in from Chrome or Edge on a computer. Press **F12** or right-click and select **Inspect**, then open **Application → Storage → Cookies → https://www.kidsnote.com**. Copy the **Value** from the `sessionid` row into **Kidsnote session cookie (sessionid)**, save, and restart the app. Repeat when it expires. [Kidsnote web sign-in](https://www.kidsnote.com/kr/login)

The first backup starts within 30 seconds of the first start. After that, updates and restarts keep the schedule; an overdue run starts at a random time 1–30 minutes after startup so installations don't hit Kidsnote together, and a failed or stopped run is retried within 1–30 minutes. Each repeat run waits 24 hours by default (6–168 hours; values under 6 run every 6 hours), with up to 30 minutes added to stagger traffic. **지금 동기화** is available 15 minutes after the previous sync finishes. Only records from the last 30 days are re-checked weekly; older records are fetched again only when their edit time or comment count changes, and schedule/temperature months that ended over two months ago are fetched once. To back up selected children, enter their numeric Kidsnote IDs (for example, `1234567`) in **Child IDs**. After signing in, look for the `id` next to each child's `name` on the linked page, or read the ID next to their name in the archive's child filter after a backup. Leave the list blank to back up every linked child. [Kidsnote child IDs](https://www.kidsnote.com/api/v1/me/children/)

Files are stored in the app's `/config/backup` directory. To open them from a PC, install the **Samba share** app, set a username and password on its Configuration tab and start it, then open `\\<Home Assistant IP>\addon_configs\<repository-ID>_kidsnote_backup\backup` and sign in with that Samba username and password (not your Home Assistant login). On a Mac use `smb://<Home Assistant IP>/addon_configs`. Some Samba share versions name the share `app_configs`. The **💾 백업** (backup) button in the archive shows this installation's exact folder path, photo/video counts, size and free space, and lets you download each child's photos and videos as one original-quality ZIP per month. Each item has metadata and local attachments. Reports, albums and notices also have a `note.txt`. Check `status.json` and the app log for run results. A partial run keeps completed downloads and retries missing files on the next run.

Open **Web UI** to browse reports, media and comments, search by text, and review supply requests and upcoming dates extracted from readable attachments and posts. The viewer requires an administrator account and Supervisor 2026.11.0 or later.

**License and disclaimer.** Kidsnote HA Backup is an independent project and is unaffiliated with Kidsnote and Home Assistant. It is provided as is under the redchupa Source-Available License 1.0 (RSAL-1.0). To the extent permitted by applicable law, the authors and copyright holders disclaim warranties and liability for losses arising from its use. Users are responsible for complying with Kidsnote’s terms, respecting data access permissions, and checking their backups. [License](https://github.com/redchupa/kidsnote-ha-backup/blob/main/LICENSE)

## 네트워크 포트로 직접 열기 (선택)

관리자가 아닌 가족 계정이나 다른 기기에서 사이드바 없이 보고 싶을 때 씁니다.

1. 앱의 **구성** 탭에서 **외부 접속 비밀번호** (`web_password`)를 8자 이상으로 정하고 저장합니다.
2. **구성 → 네트워크**의 포트 번호를 확인합니다. 기본값은 **28099**이고, 다른 앱과 겹치면 바꿔도 됩니다. 칸을 비우면 포트가 닫힙니다.
3. 앱을 다시 시작한 뒤 `http://<Home Assistant 주소>:28099` 를 엽니다. 브라우저가 로그인 창을 띄우면 아이디는 아무거나, 비밀번호는 1번에서 정한 값을 넣습니다.

알아둘 점:

- 이 포트는 Home Assistant 로그인을 거치지 않습니다. 비밀번호를 비워두면 직접 접속은 꺼진 채로 안내 페이지만 보입니다.
- 직접 접속은 **보기 전용**입니다. 설정 변경과 지금 동기화는 사이드바에서 하세요.
- 같은 주소에서 비밀번호를 10번 틀리면 15분 동안 막습니다.
- 아이 사진과 알림장이 들어 있으니 공유기 포트포워딩으로 인터넷에 그대로 열지 마세요. 밖에서 볼 때는 VPN(Tailscale 등)이나 HTTPS 리버스 프록시를 거치세요. 일반 HTTP라 비밀번호가 암호화되지 않습니다.
