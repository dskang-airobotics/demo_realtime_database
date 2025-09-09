# 간단한 테스트용 데이터 전송 스크립트
import firebase_admin
from firebase_admin import credentials, db
import time

# Firebase 초기화
cred = credentials.Certificate("bmapp-e67d8-firebase-adminsdk-fbsvc-ae5c29d683.json")
database_url = "https://bmapp-e67d8-test.asia-southeast1.firebasedatabase.app/"

if not firebase_admin._apps:
    firebase_admin.initialize_app(cred, {'databaseURL': database_url})

ref = db.reference()

def send_test_message():
    """PC-001에 테스트 메시지 전송"""
    pc_id = "PC-001"
    
    # 테스트 데이터
    test_data = {
        'message': '테스트 메시지입니다!',
        'timestamp': time.time(),
        'sender': 'test_sender'
    }
    
    try:
        # pc_commands/PC-001에 데이터 저장
        pc_ref = ref.child('pc_commands').child(pc_id)
        new_ref = pc_ref.push()
        new_ref.set(test_data)
        
        print(f"✅ PC-001에 테스트 메시지 전송 완료!")
        print(f"   메시지 ID: {new_ref.key}")
        print(f"   내용: {test_data['message']}")
        
    except Exception as e:
        print(f"❌ 전송 실패: {e}")

if __name__ == "__main__":
    print("PC-001 테스트 메시지 전송 중...")
    send_test_message()
