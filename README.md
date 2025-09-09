# Firebase PC 명령어 전송기

Firebase Realtime Database를 사용하여 PC에 명령어를 전송하고 상태를 모니터링하는 Next.js 웹 애플리케이션입니다.

## 기능

- 📤 **명령어 전송**: PC에 다양한 명령어를 전송할 수 있습니다
- 📡 **실시간 모니터링**: PC의 상태와 명령어 처리 결과를 실시간으로 확인할 수 있습니다
- 🎯 **PC ID 설정**: 여러 PC를 대상으로 명령어를 전송할 수 있습니다
- ⚡ **빠른 명령어**: 자주 사용하는 명령어를 버튼으로 빠르게 전송할 수 있습니다

## 설치 및 실행

### 1. 의존성 설치

```bash
npm install
```

### 2. Firebase 설정

Firebase 프로젝트 설정을 완료해야 합니다. 다음 단계를 따라하세요:

#### 2.1 Firebase 콘솔에서 설정 확인

1. [Firebase 콘솔](https://console.firebase.google.com/)에 접속합니다
2. `bmapp-e67d8` 프로젝트를 선택합니다
3. 프로젝트 설정(⚙️) > 일반 탭으로 이동합니다

#### 2.2 Web 앱 설정

1. "내 앱" 섹션에서 웹 앱을 추가합니다 (아직 없다면)
2. 앱 닉네임을 입력하고 "앱 등록"을 클릭합니다
3. Firebase SDK 설정에서 다음 정보를 복사합니다:
   - `apiKey` (API 키)
   - `appId` (앱 ID)

#### 2.3 코드에서 설정 업데이트

`src/lib/firebase.ts` 파일을 열어서 다음 값들을 실제 값으로 교체하세요:

```typescript
const firebaseConfig = {
  apiKey: "실제_API_키_여기에_입력", // Firebase 콘솔에서 복사한 API 키
  authDomain: "bmapp-e67d8.firebaseapp.com",
  databaseURL: "https://bmapp-e67d8-test.asia-southeast1.firebasedatabase.app/",
  projectId: "bmapp-e67d8",
  storageBucket: "bmapp-e67d8.appspot.com",
  messagingSenderId: "103886608826674547424",
  appId: "실제_앱_ID_여기에_입력", // Firebase 콘솔에서 복사한 앱 ID
};
```

**중요**: `apiKey`와 `appId`는 Firebase 콘솔에서 실제 값으로 교체해야 합니다.

### 3. Firebase Realtime Database 규칙 설정

Firebase 콘솔에서 Realtime Database 규칙을 다음과 같이 설정하세요:

```json
{
  "rules": {
    "pc_commands": {
      "$pcId": {
        ".read": true,
        ".write": true
      }
    }
  }
}
```

### 4. 개발 서버 실행

```bash
npm run dev
```

브라우저에서 [http://localhost:3000](http://localhost:3000)을 열어 애플리케이션을 확인하세요.

## 사용법

### 명령어 전송

1. **PC ID 설정**: 대상 PC의 ID를 입력합니다 (기본값: PC-001)
2. **빠른 명령어 사용**: 미리 정의된 명령어 버튼을 클릭하거나
3. **직접 입력**: 명령어와 인수를 직접 입력합니다
4. **전송**: "명령어 전송" 버튼을 클릭합니다

### 상태 모니터링

1. "상태 모니터" 탭을 클릭합니다
2. 실시간으로 PC의 명령어 처리 상태를 확인할 수 있습니다
3. 각 명령어의 상태는 다음과 같이 표시됩니다:
   - 🟡 **pending**: 대기 중
   - 🟢 **processed**: 처리 완료
   - 🔴 **error**: 오류 발생

## 명령어 형식

전송되는 명령어는 다음과 같은 형식입니다:

```json
{
  "command": "say_hello",
  "args": ["World", "!"],
  "timestamp": 1678886400000,
  "status": "pending"
}
```

## PC 클라이언트 연동

이 웹 애플리케이션은 Python PC 클라이언트와 연동됩니다. PC 클라이언트는 다음과 같은 경로를 모니터링합니다:

```
pc_commands/{PC_ID}
```

PC 클라이언트가 명령어를 처리하면 `status`를 `"processed"`로 업데이트합니다.

## 기술 스택

- **Frontend**: Next.js 14, React, TypeScript
- **Styling**: Tailwind CSS
- **Database**: Firebase Realtime Database
- **State Management**: React Hooks

## 프로젝트 구조

```
src/
├── app/
│   └── page.tsx              # 메인 페이지
├── components/
│   ├── CommandSender.tsx     # 명령어 전송 컴포넌트
│   └── PCStatusMonitor.tsx   # 상태 모니터링 컴포넌트
└── lib/
    ├── firebase.ts           # Firebase 설정
    └── database.ts           # 데이터베이스 연동 로직
```

## 문제 해결

### Firebase 연결 오류

1. Firebase 프로젝트에서 Realtime Database가 활성화되어 있는지 확인
2. `.env.local` 파일의 설정값이 올바른지 확인
3. Firebase 프로젝트의 Database URL이 정확한지 확인

### 명령어 전송 실패

1. Firebase Realtime Database 규칙이 올바르게 설정되어 있는지 확인
2. 네트워크 연결 상태 확인
3. 브라우저 개발자 도구의 콘솔에서 오류 메시지 확인

## 라이선스

MIT License
