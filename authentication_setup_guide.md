# Firebase 인증 설정 가이드

## 1. Firebase Console에서 보안 규칙 설정

### Firebase Console 접속

1. [Firebase Console](https://console.firebase.google.com/) 접속
2. 프로젝트 `bmapp-e67d8` 선택
3. **Realtime Database** → **규칙** 탭 클릭

### 보안 규칙 적용

`firebase_rules_authenticated.json` 파일의 내용을 복사해서 붙여넣기:

```json
{
  "rules": {
    "pc_commands": {
      "$pc_id": {
        ".read": "auth != null",
        ".write": "auth != null"
      }
    },
    "authorized_keys": {
      ".read": "auth != null",
      ".write": "auth != null"
    },
    "users": {
      "$uid": {
        ".read": "auth != null && auth.uid == $uid",
        ".write": "auth != null && auth.uid == $uid"
      }
    }
  }
}
```

4. **게시** 버튼 클릭

## 2. 사용자 등록 및 권한 설정

### 관리자 사용자 생성

```bash
python data_sender_authenticated.py
```

이 스크립트를 실행하면:

- 관리자 사용자 (`admin-001`) 생성
- 일반 사용자들 (`user-001`, `user-002`) 생성
- 각 사용자별 PC 접근 권한 설정

### 사용자 목록 확인

```python
from data_sender_authenticated import list_users
list_users()
```

## 3. 인증된 클라이언트 실행

### PC 클라이언트 실행

```bash
python api_comm_client_authenticated.py
```

### 인증된 데이터 전송

```bash
python data_sender_authenticated.py
```

## 4. 사용자 관리

### 새 사용자 추가

```python
from data_sender_authenticated import create_authenticated_user

# PC-001에만 접근 가능한 사용자
create_authenticated_user("new-user-001", ["PC-001"], "user")

# 여러 PC에 접근 가능한 관리자
create_authenticated_user("admin-002", ["PC-001", "PC-002", "PC-003"], "admin")
```

### 사용자 권한 수정

Firebase Console에서 직접 수정하거나 코드로 수정:

```python
# 사용자 비활성화
ref.child('users').child('user-001').child('active').set(False)

# 사용자 PC 권한 추가
ref.child('users').child('user-001').child('allowed_pcs').push().set('PC-003')
```

## 5. 보안 규칙 설명

### `pc_commands` 규칙

- `auth != null`: 인증된 사용자만 접근 가능
- 모든 PC 명령에 대해 읽기/쓰기 권한 확인

### `users` 규칙

- `auth.uid == $uid`: 자신의 정보만 접근 가능
- 사용자는 자신의 데이터만 읽기/쓰기 가능

### `authorized_keys` 규칙

- 인증된 사용자만 접근 가능
- 키 관리용 데이터베이스

## 6. 테스트 방법

### 1. 권한 있는 사용자로 전송

```python
send_authenticated_message("PC-001", "테스트 메시지", "admin-001")
```

### 2. 권한 없는 사용자로 전송 (실패해야 함)

```python
send_authenticated_message("PC-002", "이 메시지는 실패해야 함", "user-001")  # user-001은 PC-002에 접근 권한 없음
```

### 3. 클라이언트에서 메시지 수신 확인

```bash
python api_comm_client_authenticated.py
```

## 7. 문제 해결

### 인증 실패 시

1. Firebase Console에서 보안 규칙이 올바르게 설정되었는지 확인
2. 사용자 권한이 올바르게 설정되었는지 확인
3. Firebase 프로젝트 설정 확인

### 권한 오류 시

1. 사용자의 `allowed_pcs` 리스트 확인
2. 사용자의 `active` 상태 확인
3. Firebase 보안 규칙 로그 확인

## 8. 보안 고려사항

- 서비스 계정 키 파일을 안전하게 보관
- 프로덕션 환경에서는 더 엄격한 보안 규칙 사용
- 정기적으로 사용자 권한 검토
- 로그 모니터링 설정
