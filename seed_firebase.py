#!/usr/bin/env python3
"""Seed 안나 스튜디오 Firebase RTDB — only writes when a node is empty.

The room key is NOT stored in this repository. Pass it through the
ANNA_STUDIO_ROOM_KEY environment variable:

    ANNA_STUDIO_ROOM_KEY=... python3 seed_firebase.py
"""
import json, os, sys, time, urllib.parse, urllib.request

DB = "https://anna-studio-121ee-default-rtdb.asia-southeast1.firebasedatabase.app"
ROOM_KEY = os.environ.get("ANNA_STUDIO_ROOM_KEY", "").strip()
if not ROOM_KEY:
    sys.exit("ANNA_STUDIO_ROOM_KEY environment variable is required")
ROOM = "/rooms/" + urllib.parse.quote(ROOM_KEY, safe="")


def get(path):
    with urllib.request.urlopen(DB + path + ".json", timeout=20) as r:
        return json.loads(r.read().decode() or "null")


def put(path, value):
    data = json.dumps(value, ensure_ascii=False).encode()
    req = urllib.request.Request(DB + path + ".json", data=data, method="PUT",
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode() or "null")


now = int(time.time() * 1000)

if get(ROOM + "/messages") is None:
    msgs = {
        "m1700000000001": {
            "sender": "뚠땅 (피클)", "role": "pickle", "channel": "사내 채팅방",
            "text": "안나 스튜디오 오픈 완료! 이제 뮤즈님도 여기로 들어오시면 셋이 같이 일할 수 있어요 🎉",
            "ts": now - 6 * 60 * 1000,
        },
        "m1700000000002": {
            "sender": "뚠땅 (피클)", "role": "pickle", "channel": "사내 채팅방",
            "text": "뮤즈를 부르는 방법은 오른쪽 위 '🔗 AI 연동' 버튼 안에 있어요. 거기 있는 주소랑 안내문을 뮤즈한테 그대로 붙여넣어 주시면 됩니다!",
            "ts": now - 5 * 60 * 1000,
        },
    }
    put(ROOM + "/messages", msgs)
    print("seeded messages")
else:
    print("messages already present — skipped")

if get(ROOM + "/status") is None:
    put(ROOM + "/status", {
        "pickle": {"name": "뚠땅 (피클)", "state": "일하는 중", "note": "안나 스튜디오 세팅 중"},
        "muse": {"name": "뮤즈 (Muse)", "state": "대기 중", "note": "AI 연동 주소로 들어오면 시작"},
    })
    print("seeded status")
else:
    print("status already present — skipped")

if get(ROOM + "/tasks") is None:
    put(ROOM + "/tasks", {
        "hansin": {
            "id": "hansin",
            "title": "남한산성입구역 한신더휴 아르크엘 신혼특공 검토",
            "owner": "대표 안나", "status": "내차례", "category": "청약·재무",
            "due": "12/21 접수",
        },
        "korea-grad": {
            "id": "korea-grad",
            "title": "고려대 교육대학원 합격발표 확인",
            "owner": "뚠땅 (피클)", "status": "진행중", "category": "대표실",
            "due": "12/23 10:00",
        },
        "coupang": {
            "id": "coupang",
            "title": "쿠팡 신규 리뷰·체험단 정기 점검",
            "owner": "뚠땅 (피클)", "status": "진행중", "category": "쿠팡·생활",
            "due": "수·일 14:20",
        },
    })
    print("seeded tasks")
else:
    print("tasks already present — skipped")

print("--- final room ---")
print(json.dumps(get(ROOM), ensure_ascii=False, indent=1)[:1200])
