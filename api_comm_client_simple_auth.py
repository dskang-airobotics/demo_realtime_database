# 간단한 키 기반 인증을 사용한 클라이언트
import firebase_admin
from firebase_admin import credentials, auth
from firebase_admin import db
import time
import hashlib

# Firebase Admin SDK 초기화
try:
    cred = credentials.Certificate("bmapp-e67d8-firebase-adminsdk-fbsvc-ae5c29d683.json")
    database_url = "https://bmapp-e67d8-test.asia-southeast1.firebasedatabase.app/"
    
    if not firebase_admin._apps:
        firebase_admin.initialize_app(cred, {'databaseURL': database_url})
        print("Firebase Admin SDK가 성공적으로 초기화되었습니다.")
    
    ref = db.reference()
    print("Firebase Realtime Database에 연결되었습니다.")
    
except Exception as e:
    print(f"Firebase 초기화 중 오류 발생: {e}")
    exit(1)

# PC 클라이언트 설정
PC_ID = "PC-001"
SECRET_KEY = "your-secret-key-here"  # 실제 사용시에는 환경변수나 설정파일에서 가져오세요

def generate_access_token(pc_id, secret_key):
    """PC ID와 시크릿 키를 기반으로 액세스 토큰 생성"""
    token_data = f"{pc_id}:{secret_key}"
    return hashlib.sha256(token_data.encode()).hexdigest()

def verify_access_token(token, pc_id, secret_key):
    """액세스 토큰 검증"""
    expected_token = generate_access_token(pc_id, secret_key)
    return token == expected_token

def check_authorization(pc_id):
    """인증된 키인지 확인"""
    try:
        # authorized_keys에서 해당 PC ID의 키 확인
        auth_ref = ref.child('authorized_keys').child(pc_id)
        stored_key = auth_ref.get()
        
        if stored_key and stored_key == SECRET_KEY:
            print(f"PC {pc_id} 인증 성공")
            return True
        else:
            print(f"PC {pc_id} 인증 실패")
            return False
    except Exception as e:
        print(f"인증 확인 중 오류: {e}")
        return False

# 리스너 함수
def on_snapshot(event):
    print("---------------------------------------------")
    print("새로운 메시지 감지!")
    print(f"이벤트 유형: {event.event_type}")
    print(f"경로: {event.path}")
    print(f"데이터: {event.data}")

# 메인 실행
try:
    # 인증 확인
    if not check_authorization(PC_ID):
        print("인증에 실패했습니다. 서버 관리자에게 문의하세요.")
        exit(1)
    
    # 리스너 설정
    print(f"리스너를 설정합니다: pc_commands/{PC_ID}")
    ref.child('pc_commands').child(PC_ID).listen(on_snapshot)
    print("리스너가 성공적으로 설정되었습니다.")
    
    # 메인 루프
    print("메시지 대기 중... (Ctrl+C로 종료)")
    while True:
        time.sleep(1)
        
except KeyboardInterrupt:
    print("\n클라이언트 종료.")
except Exception as e:
    print(f"오류 발생: {e}")
    exit(1)
