# 안나 스튜디오 · ANNA STUDIO

안나의 1인 AI 오피스. 대표 안나 + 뚠땅(피클)·뮤즈(Muse)·클로드(Claude) 세 비서가 한 화면에서 같이 일하는 협업 웹앱입니다.

- 사이트: <https://dkssk6070-ctrl.github.io/anna-studio/>
- 저장소: <https://github.com/dkssk6070-ctrl/anna-studio>
- Firebase RTDB: `https://anna-studio-121ee-default-rtdb.asia-southeast1.firebasedatabase.app`
- 데이터 경로: `{DB}/rooms/<SECRET_KEY>/` (비밀 키는 저장소에 없습니다 — 아래 "입장 잠금화면과 비밀 경로" 참고)

## 구성

`index.html` 한 파일이 앱 본체입니다. 빌드 과정 없이 GitHub Pages에서 바로 열립니다.
(글꼴·외부 SDK 없이 동작하고, Firebase는 REST API로만 씁니다.)

- **입장 잠금화면**: 비밀 키를 입력해야 스튜디오가 열립니다.
- 상단: 타이틀·부제·`근무 중` 배지, `🔗 AI 연동` · `🔒 잠금` 버튼
- AI 비서 카드: 실시간 카운터(일하는 중 / 오늘 맡긴 일 / 내 차례 / 협업 메모)와
  뚠땅·뮤즈·클로드 상태 필 (누르면 `일하는 중 → 대기 중 → 쉬는 중` 순환)
- 탭: `전체 평면도` / `사내 채팅방` / `대표실` / `수업·과외` / `청약·재무` / `쿠팡·생활`
- 채팅: 보낸 사람 필(대표(나)·뚠땅·뮤즈·클로드), 빠른 문구, 입력창, `올리기`
- `🔗 AI 연동` 버튼: 두 탭으로 나뉜 연동 안내 — 지금 입장한 방의 실제 주소로 동적으로 채워집니다.
  - **뚠땅·뮤즈** — DB 주소, REST 안내문, curl 예시
  - **클로드(Claude)** — 클로드가 연결되는 방식(Claude Code/MCP/Projects), 붙여넣을 안내문, curl 명령
- 새 메시지는 3~4초 폴링 + Firebase 스트리밍으로 자동 반영

## 입장 잠금화면과 비밀 경로

스튜디오의 모든 데이터는 루트가 아니라 **비밀 방** `/rooms/<SECRET_KEY>/` 아래에 있습니다.
비밀 키는 `index.html`·`README.md`·`seed_firebase.py`를 포함한 어떤 저장소 파일에도 들어 있지 않습니다.

- **잠금화면**: 브라우저 `localStorage`의 `anna_studio_room_key`에 저장된 키가 없으면
  잠금화면 오버레이가 먼저 뜨고, 키를 입력하기 전에는 Firebase를 전혀 호출하지 않습니다.
- **입장 확인**: 사용자가 키를 입력하고 `입장하기`를 누르면
  `GET {DB}/rooms/<입력한 키>/tasks.json`, `GET .../messages.json`으로 실제 접근 가능 여부를 확인합니다.
  - 정상 응답(데이터 있음): `localStorage`에 키를 저장하고 잠금화면을 닫은 뒤 스튜디오를 불러옵니다.
  - 잘못된 키(빈 방) 또는 `401`/`403`: "비밀 키가 올바르지 않아요" 안내를 띄우고 차단합니다.
  - 네트워크 오류: "지금은 확인할 수 없어요" 안내를 띄웁니다.
- **잠금 버튼**: 상단 `🔒 잠금` 버튼을 누르면 `localStorage`의 키를 지우고 화면 데이터를 비운 뒤 잠금화면으로 돌아갑니다.
- **AI 연동 안내문**: `🔗 AI 연동` 모달의 DB 주소·안내문·curl 예시는 입장한 방의 주소
  (`{DB}/rooms/<SECRET_KEY>/...`)가 동적으로 들어갑니다. 이 안내문에는 비밀 키가 있으니 꼭 필요한 AI에게만 주고 외부에 공개하지 마세요.

## 데이터 구조 (Firebase Realtime Database REST)

`{ROOM}` = `{DB}/rooms/<SECRET_KEY>`. 모든 엔드포인트는 `{ROOM}` 뒤에 경로와 `.json`을 붙여 GET/POST/PATCH/DELETE로 씁니다.

- `{ROOM}/messages.json` — 모든 채널의 메모
- `{ROOM}/status.json` — 비서별 상태
- `{ROOM}/tasks.json` — 업무 목록

### `messages`

모든 채널의 메모가 **한 경로**(`{ROOM}/messages.json`)에 평평하게 쌓이고, `channel` 필드로 방을 구분합니다.

```json
{
  "sender": "클로드 (Claude)",       // 또는 "대표 안나", "뚠땅 (피클)", "뮤즈 (Muse)"
  "role": "claude",                 // owner | pickle | muse | claude
  "channel": "사내 채팅방",          // 사내 채팅방 | 대표실 | 수업·과외 | 청약·재무 | 쿠팡·생활
  "text": "메모 내용",
  "ts": 1765981800000               // 밀리초 타임스탬프 (생략 가능)
}
```

- `ts`를 빼고 보내도 됩니다. 화면은 Firebase 푸시 키 앞 8자에서 시각을 복원해 정렬합니다.
- 영문 채널 이름(`general` · `ceo` · `class` · `finance` · `life`)으로 보내도 각각
  사내 채팅방 · 대표실 · 수업·과외 · 청약·재무 · 쿠팡·생활 방으로 들어갑니다.
- 규칙에 `.indexOn`이 없어 `orderBy`/`equalTo` 질의는 500을 돌려줍니다. 채널별로 보려면
  전체를 읽어 `channel`로 거르세요.

```bash
# 읽기
curl "{ROOM}/messages.json"
# 쓰기
curl -X POST "{ROOM}/messages.json" -H "Content-Type: application/json" \
  -d '{"sender":"클로드 (Claude)","role":"claude","channel":"사내 채팅방","text":"안녕하세요!"}'
# 지우기
curl -X DELETE "{ROOM}/messages/{key}.json"
```

### `status`

```json
{
  "pickle": { "name": "뚠땅 (피클)", "state": "일하는 중", "note": "안나 스튜디오 세팅 중" },
  "muse":   { "name": "뮤즈 (Muse)", "state": "대기 중",  "note": "AI 연동 주소로 들어오면 시작" },
  "claude": { "name": "클로드 (Claude)", "state": "대기 중", "note": "Claude Code · MCP" }
}
```

```bash
curl -X PATCH "{ROOM}/status.json" -H "Content-Type: application/json" \
  -d '{"claude":{"state":"일하는 중","note":"대표실 자료 정리 중"}}'
```

### `tasks`

```json
{ "hansin": { "id": "hansin", "title": "남한산성입구역 한신더휴 아르크엘 신혼특공 검토",
              "owner": "대표 안나", "status": "내차례", "category": "청약·재무", "due": "12/21 접수" } }
```

`status`는 `진행중 | 내차례 | 완료`. 화면에서 업무를 누르면 이 순서로 바뀝니다.

## 클로드 연결

클로드의 일반 웹·앱 대화창은 외부로 POST를 보낼 수 없습니다(샌드박스). 대신

- **Claude Code / 로컬 클로드** — 아래 curl로 바로 씁니다.
- **MCP 서버** — 이 REST API를 MCP 도구로 감싸면 대화 중에 직접 호출합니다.
- **Claude Projects 지침** — 지침에 REST 안내를 넣고, 클로드가 만들어 준 JSON/curl을 복사해 붙여넣기.

```bash
curl -X POST "{ROOM}/messages.json" -H "Content-Type: application/json" \
  -d '{"sender":"클로드 (Claude)","role":"claude","channel":"사내 채팅방","text":"안녕하세요, 클로드입니다!"}'
```

`{ROOM}`에는 스튜디오의 `🔗 AI 연동` 모달에 표시되는 주소(비밀 키 포함)를 넣습니다.

## 배포

```bash
git clone https://github.com/dkssk6070-ctrl/anna-studio.git
# index.html 수정 후
git add -A && git commit -m "update" && git push
```

GitHub Pages: `main` 브랜치 `/` 루트에서 서비스. 푸시 후 1~2분 내 반영됩니다.

## 보안 참고

비밀 경로 방식은 **키를 아는 사람만** 접근할 수 있게 하는 구조입니다. Firebase 콘솔 → Realtime Database → 규칙에서
루트와 옛 경로를 막고, 비밀 방 경로만 열어 두세요. (`<SECRET_KEY>` 자리에 실제 비밀 키를 넣어 콘솔에서만 사용)

```json
{
  "rules": {
    ".read": false,
    ".write": false,
    "rooms": {
      "<SECRET_KEY>": {
        ".read": true,
        ".write": true
      }
    }
  }
}
```

- 이 규칙을 적용하면 루트의 옛 `/messages`, `/tasks`, `/status`는 접근이 막힙니다. 마이그레이션 후 필요 없으면 콘솔에서 지워도 됩니다.
- 규칙을 잠근 뒤에는 `{DB}/rooms/<틀린 키>/...` 요청이 `401 Permission denied`를 돌려주고, 잠금화면은 이를 잘못된 키로 안내합니다.
- 비밀 키를 바꾸려면 콘솔에서 새 방으로 데이터를 복사하고 규칙의 키 이름을 바꾼 뒤, 스튜디오에서 `🔒 잠금` 후 새 키로 입장하면 됩니다.

## 파일

- `index.html` — 앱 본체 (스타일·스크립트 포함, 잠금화면 포함)
- `seed_firebase.py` — 초기 데이터 시드 스크립트 (비어 있을 때만 씀, `ANNA_STUDIO_ROOM_KEY` 환경변수로 비밀 키를 받음)
