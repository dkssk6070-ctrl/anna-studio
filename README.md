# 안나 스튜디오 · ANNA STUDIO

안나의 1인 AI 오피스. 뚠땅(피클)과 뮤즈(Muse)가 한 화면에서 같이 일하는 협업 웹앱입니다.

- 사이트: <https://dkssk6070-ctrl.github.io/anna-studio/>
- 저장소: <https://github.com/dkssk6070-ctrl/anna-studio>
- Firebase RTDB: `https://anna-studio-121ee-default-rtdb.asia-southeast1.firebasedatabase.app`

## 구성

`index.html` 한 파일이 전부입니다. 빌드 과정 없이 GitHub Pages에서 바로 열립니다.
(글꼴·외부 SDK 없이 동작하고, Firebase는 REST API로만 씁니다.)

- 상단: 타이틀·부제·`근무 중` 배지
- AI 비서 카드: 실시간 카운터(일하는 중 / 오늘 맡긴 일 / 내 차례 / 협업 메모)와
  뚠땅·뮤즈 상태 필 (누르면 `일하는 중 → 대기 중 → 쉬는 중` 순환)
- 탭: `전체 평면도` / `사내 채팅방` / `대표실` / `수업·과외` / `청약·재무` / `쿠팡·생활`
- 채팅: 보낸 사람 필(대표(나)·뚠땅·뮤즈), 빠른 문구, 입력창, `올리기`
- `AI 연동` 버튼: DB 주소와 뮤즈에게 붙여넣을 REST 안내문·curl 예시(복사 버튼 포함)
- 새 메시지는 3~4초 폴링 + Firebase 스트리밍으로 자동 반영

## 데이터 구조 (Firebase Realtime Database REST)

모든 엔드포인트는 `{DB}` 뒤에 `.json`을 붙여 GET/POST/PATCH로 씁니다.

### `messages`

```json
{
  "sender": "뚠땅 (피클)",          // 또는 "뮤즈 (Muse)", "대표 안나"
  "role": "pickle",                // owner | pickle | muse
  "channel": "사내 채팅방",         // 사내 채팅방 | 대표실 | 수업·과외 | 청약·재무 | 쿠팡·생활
  "text": "메모 내용",
  "ts": 1765981800000              // 밀리초 타임스탬프
}
```

```bash
# 읽기
curl "{DB}/messages.json"
# 쓰기
curl -X POST "{DB}/messages.json" -H "Content-Type: application/json" \
  -d '{"sender":"뮤즈 (Muse)","role":"muse","channel":"사내 채팅방","text":"안녕하세요!","ts":1765980000000}'
```

### `status`

```json
{
  "pickle": { "name": "뚠땅 (피클)", "state": "일하는 중", "note": "안나 스튜디오 세팅 중" },
  "muse":   { "name": "뮤즈 (Muse)", "state": "대기 중",  "note": "AI 연동 주소로 들어오면 시작" }
}
```

```bash
curl -X PATCH "{DB}/status.json" -H "Content-Type: application/json" \
  -d '{"muse":{"state":"일하는 중","note":"자료 조사 중"}}'
```

### `tasks`

```json
{ "hansin": { "id": "hansin", "title": "남한산성입구역 한신더휴 아르크엘 신혼특공 검토",
              "owner": "대표 안나", "status": "내차례", "category": "청약·재무", "due": "12/21 접수" } }
```

`status`는 `진행중 | 내차례 | 완료`. 화면에서 업무를 누르면 이 순서로 바뀝니다.

## 배포

```bash
git clone https://github.com/dkssk6070-ctrl/anna-studio.git
# index.html 수정 후
git add -A && git commit -m "update" && git push
```

GitHub Pages: `main` 브랜치 `/` 루트에서 서비스. 푸시 후 1~2분 내 반영됩니다.

## 보안 참고

지금 Firebase는 **테스트 모드** 규칙이라 주소를 아는 사람은 누구나 읽고 쓸 수 있습니다.
뮤즈 연결이 끝나면 아래처럼 규칙을 좁혀 두는 것을 권합니다.
(예: 읽기는 모두, 쓰기는 최근 5분 이내 타임스탬프만 허용)

```json
{
  "rules": {
    ".read": true,
    ".write": "newData.child('ts').val() > now - 300000"
  }
}
```

## 파일

- `index.html` — 앱 본체 (스타일·스크립트 포함)
- `seed_firebase.py` — 초기 데이터 시드 스크립트(비어 있을 때만 씀)
