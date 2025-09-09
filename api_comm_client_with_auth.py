# Firebase Authentication을 사용한 보안 클라이언트
import firebase_admin
from firebase_admin import credentials, auth
from firebase_admin import db
import time

# Firebase Admin SDK 초기화
try:
    cred = credentials.Certificate("bmapp-e67d8-firebase-adminsdk-fbsvc-ae5c29d683.json")
    database_url = "https://bmapp-e67d8-test.asia-southeast1.firebasedatabase.app/"
    
    if not firebase_admin._apps:
        firebase_admin.initialize_app(cred, {'databaseURL': database_url})
        print("Firebase Admin SDK가 성공적으로 초기화되었습니다.")
    
    ref = db.reference('pc_commands')
    print("Firebase Realtime Database에 연결되었습니다.")
    
except Exception as e:
    print(f"Firebase 초기화 중 오류 발생: {e}")
    exit(1)

# PC 클라이언트의 고유 ID
PC_ID = "PC-001"

# 사용자 인증 (이메일/비밀번호 또는 커스텀 토큰)
def authenticate_user():
    # 방법 1: 커스텀 토큰 생성 (서버에서)
    custom_token = auth.create_custom_token('user-123', {'pc_id': PC_ID})
    print(f"커스텀 토큰 생성됨: {custom_token.decode('utf-8')}")
    return custom_token

# 리스너 함수
def on_snapshot(event):
    print("---------------------------------------------")
    print("새로운 메시지 감지!")
    print(f"이벤트 유형: {event.event_type}")
    print(f"경로: {event.path}")
    print(f"데이터: {event.data}")

# 인증 후 리스너 설정
try:
    # 커스텀 토큰 생성
    custom_token = authenticate_user()
    
    print(f"리스너를 설정합니다: pc_commands/{PC_ID}")
    ref.child(PC_ID).listen(on_snapshot)
    print("리스너가 성공적으로 설정되었습니다.")
    
except Exception as e:
    print(f"리스너 설정 중 오류 발생: {e}")
    exit(1)

# 메인 루프
try:
    print("메시지 대기 중... (Ctrl+C로 종료)")
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("\n클라이언트 종료.")
