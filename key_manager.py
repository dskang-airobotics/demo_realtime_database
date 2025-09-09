# 서버에서 키를 관리하는 스크립트
import firebase_admin
from firebase_admin import credentials, db
import secrets
import string

# Firebase Admin SDK 초기화
cred = credentials.Certificate("bmapp-e67d8-firebase-adminsdk-fbsvc-ae5c29d683.json")
database_url = "https://bmapp-e67d8-test.asia-southeast1.firebasedatabase.app/"

if not firebase_admin._apps:
    firebase_admin.initialize_app(cred, {'databaseURL': database_url})

ref = db.reference()

def generate_secure_key(length=32):
    """보안 키 생성"""
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))

def register_pc(pc_id, description=""):
    """새로운 PC 등록"""
    key = generate_secure_key()
    
    # authorized_keys에 저장
    ref.child('authorized_keys').child(pc_id).set({
        'key': key,
        'description': description,
        'created_at': firebase_admin.db.ServerValue.TIMESTAMP,
        'active': True
    })
    
    print(f"PC {pc_id} 등록 완료")
    print(f"키: {key}")
    print(f"설명: {description}")
    return key

def revoke_pc(pc_id):
    """PC 접근 권한 취소"""
    ref.child('authorized_keys').child(pc_id).child('active').set(False)
    print(f"PC {pc_id} 접근 권한이 취소되었습니다.")

def list_authorized_pcs():
    """인증된 PC 목록 조회"""
    authorized_pcs = ref.child('authorized_keys').get()
    if authorized_pcs:
        print("인증된 PC 목록:")
        for pc_id, data in authorized_pcs.items():
            status = "활성" if data.get('active', False) else "비활성"
            print(f"- {pc_id}: {status} ({data.get('description', '설명 없음')})")
    else:
        print("인증된 PC가 없습니다.")

# 사용 예시
if __name__ == "__main__":
    print("=== PC 키 관리 시스템 ===")
    
    # PC 등록 예시
    # register_pc("PC-001", "메인 서버")
    # register_pc("PC-002", "백업 서버")
    
    # PC 목록 조회
    list_authorized_pcs()
    
    # PC 권한 취소 예시
    # revoke_pc("PC-002")
