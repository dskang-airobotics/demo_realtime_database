# 인증 기능이 포함된 데이터 전송 스크립트
import firebase_admin
from firebase_admin import credentials, auth, db
import time
import json
from datetime import datetime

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

# 사용자 설정
SENDER_USER_ID = "admin-001"  # 데이터 전송자 ID

def verify_user_permissions(user_id, pc_id):
    """사용자 권한 확인"""
    try:
        user_ref = ref.child('users').child(user_id)
        user_data = user_ref.get()
        
        if not user_data:
            print(f"❌ 사용자 {user_id} 정보를 찾을 수 없습니다.")
            return False
        
        if not user_data.get('active', False):
            print(f"❌ 사용자 {user_id}가 비활성 상태입니다.")
            return False
        
        allowed_pcs = user_data.get('allowed_pcs', [])
        if pc_id not in allowed_pcs:
            print(f"❌ 사용자 {user_id}는 PC {pc_id}에 접근할 권한이 없습니다.")
            print(f"   허용된 PC: {allowed_pcs}")
            return False
        
        print(f"✅ 사용자 {user_id}의 PC {pc_id} 접근 권한 확인됨")
        return True
        
    except Exception as e:
        print(f"❌ 권한 확인 중 오류: {e}")
        return False

def create_authenticated_user(user_id, allowed_pcs, role="user"):
    """인증된 사용자 생성 (관리자용)"""
    try:
        user_data = {
            'uid': user_id,
            'allowed_pcs': allowed_pcs,
            'role': role,
            'created_at': firebase_admin.db.ServerValue.TIMESTAMP,
            'active': True
        }
        
        ref.child('users').child(user_id).set(user_data)
        print(f"✅ 사용자 {user_id} 생성 완료")
        print(f"   허용된 PC: {allowed_pcs}")
        print(f"   역할: {role}")
        return True
        
    except Exception as e:
        print(f"❌ 사용자 생성 실패: {e}")
        return False

def send_authenticated_command(pc_id, command_data, sender_user_id):
    """인증된 사용자가 PC에 명령 전송"""
    try:
        # 1. 사용자 권한 확인
        if not verify_user_permissions(sender_user_id, pc_id):
            return None
        
        # 2. 명령 데이터에 인증 정보 추가
        command_data['timestamp'] = datetime.now().isoformat()
        command_data['sender_user_id'] = sender_user_id
        command_data['authenticated'] = True
        
        # 3. pc_commands/{PC_ID}에 데이터 저장
        pc_ref = ref.child('pc_commands').child(pc_id)
        new_command_ref = pc_ref.push()
        new_command_ref.set(command_data)
        
        print(f"✅ PC {pc_id}에 인증된 명령 전송 완료:")
        print(f"   명령 ID: {new_command_ref.key}")
        print(f"   전송자: {sender_user_id}")
        print(f"   데이터: {json.dumps(command_data, ensure_ascii=False, indent=2)}")
        
        return new_command_ref.key
        
    except Exception as e:
        print(f"❌ 인증된 명령 전송 실패: {e}")
        return None

def send_authenticated_message(pc_id, message, sender_user_id, priority="normal"):
    """인증된 사용자가 PC에 메시지 전송"""
    command_data = {
        'type': 'message',
        'content': message,
        'priority': priority
    }
    return send_authenticated_command(pc_id, command_data, sender_user_id)

def send_authenticated_system_command(pc_id, command, parameters, sender_user_id):
    """인증된 사용자가 PC에 시스템 명령 전송"""
    command_data = {
        'type': 'system_command',
        'command': command,
        'parameters': parameters or {},
        'priority': 'high'
    }
    return send_authenticated_command(pc_id, command_data, sender_user_id)

def list_users():
    """등록된 사용자 목록 조회"""
    try:
        users_ref = ref.child('users')
        users = users_ref.get()
        
        if users:
            print("📋 등록된 사용자 목록:")
            for user_id, user_data in users.items():
                status = "활성" if user_data.get('active', False) else "비활성"
                role = user_data.get('role', 'user')
                allowed_pcs = user_data.get('allowed_pcs', [])
                print(f"  - {user_id}: {status} ({role}) - PC: {allowed_pcs}")
        else:
            print("등록된 사용자가 없습니다.")
            
    except Exception as e:
        print(f"사용자 목록 조회 실패: {e}")

# 사용 예시
if __name__ == "__main__":
    print("=== 인증된 데이터 전송 시스템 ===")
    
    # 1. 관리자 사용자 생성 (최초 1회만 실행)
    print("1. 관리자 사용자 생성 중...")
    create_authenticated_user(SENDER_USER_ID, ["PC-001", "PC-002"], "admin")
    
    # 2. 일반 사용자 생성 예시
    print("2. 일반 사용자 생성 예시...")
    create_authenticated_user("user-001", ["PC-001"], "user")
    create_authenticated_user("user-002", ["PC-002"], "user")
    
    # 3. 사용자 목록 조회
    print("3. 사용자 목록 조회...")
    list_users()
    print()
    
    # 4. 인증된 메시지 전송
    print("4. 인증된 메시지 전송...")
    send_authenticated_message("PC-001", "안녕하세요! 인증된 메시지입니다.", SENDER_USER_ID)
    print()
    
    # 5. 인증된 시스템 명령 전송
    print("5. 인증된 시스템 명령 전송...")
    send_authenticated_system_command("PC-001", "restart", {"delay": 5}, SENDER_USER_ID)
    print()
    
    # 6. 권한이 없는 사용자로 전송 시도 (실패 예시)
    print("6. 권한 없는 사용자 전송 시도...")
    send_authenticated_message("PC-002", "이 메시지는 전송되지 않을 것입니다.", "user-001")  # user-001은 PC-002에 접근 권한 없음
    print()
    
    # 7. 권한이 있는 사용자로 전송 (성공 예시)
    print("7. 권한 있는 사용자 전송...")
    send_authenticated_message("PC-001", "user-001이 전송한 메시지입니다.", "user-001")  # user-001은 PC-001에 접근 권한 있음
    print()
    
    print("모든 테스트 완료!")
