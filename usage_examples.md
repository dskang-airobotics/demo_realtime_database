# PC-001 데이터 전송 사용법

## 1. 간단한 테스트 전송

```bash
python simple_test_sender.py
```

## 2. 다양한 명령 전송

```bash
python data_sender.py
```

## 3. Firestore 이벤트 처리 클라이언트

새로 추가된 기능: `on_snapshot` 이벤트를 수신하면 자동으로 Firestore의 `commands` 컬렉션에 데이터를 추가하고 Realtime Database에서 이벤트를 삭제합니다.

```bash
python firestore_event_processor.py
```

### 기능 설명

- Realtime Database의 `pc_commands/{PC_ID}` 경로를 모니터링
- 새로운 이벤트가 발생하면 Firestore의 `commands` 컬렉션에 저장
- 저장 성공 후 Realtime Database에서 해당 이벤트 삭제
- Firestore 연결 테스트 기능 포함

## 4. API 서버 실행

```bash
# Flask 설치 (필요한 경우)
pip install flask

# API 서버 실행
python api_server.py
```

### API 서버 사용 예시

#### 메시지 전송

```bash
curl -X POST http://localhost:5000/send/PC-001/message \
     -H 'Content-Type: application/json' \
     -d '{"message": "안녕하세요!"}'
```

#### 시스템 명령 전송

```bash
curl -X POST http://localhost:5000/send/PC-001/system \
     -H 'Content-Type: application/json' \
     -d '{"command": "restart", "parameters": {"delay": 5}}'
```

#### 커스텀 명령 전송

```bash
curl -X POST http://localhost:5000/send/PC-001 \
     -H 'Content-Type: application/json' \
     -d '{"type": "custom", "action": "update", "data": {"key": "value"}}'
```

## 5. Python 코드에서 직접 사용

```python
from data_sender import send_command_to_pc, send_simple_message

# 간단한 메시지 전송
send_simple_message("PC-001", "테스트 메시지")

# 커스텀 명령 전송
command_data = {
    'type': 'file_download',
    'url': 'https://example.com/file.zip',
    'destination': '/tmp/'
}
send_command_to_pc("PC-001", command_data)
```

## 데이터 구조

### Realtime Database 데이터 구조

전송되는 데이터는 다음과 같은 구조를 가집니다:

```json
{
  "type": "message",
  "content": "실제 메시지 내용",
  "timestamp": "2024-01-01T12:00:00",
  "sender": "data_sender",
  "priority": "normal"
}
```

### Firestore Commands 컬렉션 데이터 구조

`on_snapshot` 이벤트가 처리되면 Firestore의 `commands` 컬렉션에 다음과 같은 구조로 저장됩니다:

```json
{
  "pc_id": "PC-001",
  "event_path": "/-N1234567890abcdef",
  "event_data": {
    "type": "message",
    "content": "실제 메시지 내용",
    "timestamp": "2024-01-01T12:00:00",
    "sender": "data_sender",
    "priority": "normal"
  },
  "timestamp": "2024-01-01T12:00:01.123456",
  "processed_at": "2024-01-01T12:00:01.123456",
  "source": "realtime_database",
  "user_id": "user-123" // 인증된 클라이언트의 경우
}
```

## 주의사항

1. Firebase 프로젝트가 올바르게 설정되어 있는지 확인
2. 서비스 계정 키 파일이 올바른 위치에 있는지 확인
3. Firebase Realtime Database 규칙이 적절히 설정되어 있는지 확인
4. **Firestore가 활성화되어 있는지 확인** (새로운 기능 사용시)
5. Firestore 보안 규칙이 적절히 설정되어 있는지 확인

## 업데이트된 클라이언트 파일들

다음 클라이언트 파일들이 Firestore 연동 기능으로 업데이트되었습니다:

- `api_comm_client.py` - 기본 클라이언트 (Firestore 연동 추가)
- `api_comm_client_authenticated.py` - 인증된 클라이언트 (Firestore 연동 추가)
- `firestore_event_processor.py` - 새로운 전용 Firestore 이벤트 처리 클라이언트

모든 클라이언트는 `on_snapshot` 이벤트를 수신하면 자동으로:

1. Firestore의 `commands` 컬렉션에 이벤트 데이터 저장
2. Realtime Database에서 해당 이벤트 삭제
