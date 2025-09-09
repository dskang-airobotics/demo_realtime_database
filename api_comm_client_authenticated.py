# 인증 기능이 포함된 PC 클라이언트
import firebase_admin
from firebase_admin import credentials, auth, db, firestore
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
    
    # Firestore 클라이언트 초기화
    db_firestore = firestore.client()
    print("Firestore 클라이언트가 성공적으로 초기화되었습니다.")
    
except Exception as e:
    print(f"Firebase 초기화 중 오류 발생: {e}")
    exit(1)

# PC 클라이언트 설정
PC_ID = "PC-001"
USER_ID = "user-123"  # 실제 사용시에는 고유한 사용자 ID 사용

def create_custom_token(uid, additional_claims=None):
    """커스텀 토큰 생성"""
    try:
        custom_token = auth.create_custom_token(uid, additional_claims)
        print(f"커스텀 토큰 생성 완료: {uid}")
        return custom_token
    except Exception as e:
        print(f"커스텀 토큰 생성 실패: {e}")
        return None

def authenticate_with_custom_token(custom_token):
    """커스텀 토큰으로 인증"""
    try:
        # 실제 클라이언트에서는 firebase.auth().signInWithCustomToken() 사용
        # 여기서는 서버 사이드에서 토큰 검증만 수행
        decoded_token = auth.verify_id_token(custom_token.decode('utf-8'))
        print(f"토큰 검증 성공: {decoded_token['uid']}")
        return True
    except Exception as e:
        print(f"토큰 검증 실패: {e}")
        return False

def check_user_permissions(uid, pc_id):
    """사용자 권한 확인"""
    try:
        # 사용자 권한 정보 확인
        user_ref = ref.child('users').child(uid)
        user_data = user_ref.get()
        
        if not user_data:
            print(f"사용자 {uid} 정보를 찾을 수 없습니다.")
            return False
        
        # PC 접근 권한 확인
        allowed_pcs = user_data.get('allowed_pcs', [])
        if pc_id not in allowed_pcs:
            print(f"사용자 {uid}는 PC {pc_id}에 접근할 권한이 없습니다.")
            return False
        
        print(f"사용자 {uid}의 PC {pc_id} 접근 권한 확인됨")
        return True
        
    except Exception as e:
        print(f"권한 확인 중 오류: {e}")
        return False

def setup_user_permissions(uid, pc_ids):
    """사용자 권한 설정 (관리자용)"""
    try:
        user_data = {
            'uid': uid,
            'allowed_pcs': pc_ids,
            'created_at': firebase_admin.db.ServerValue.TIMESTAMP,
            'active': True
        }
        
        ref.child('users').child(uid).set(user_data)
        print(f"사용자 {uid} 권한 설정 완료: {pc_ids}")
        return True
        
    except Exception as e:
        print(f"사용자 권한 설정 실패: {e}")
        return False

def add_to_firestore_commands(event_data, event_path):
    """이벤트 데이터를 Firestore의 commands 컬렉션에 추가"""
    try:
        # Firestore에 저장할 데이터 준비
        firestore_data = {
            'pc_id': PC_ID,
            'event_path': event_path,
            'event_data': event_data,
            'timestamp': datetime.now(),
            'processed_at': datetime.now(),
            'source': 'realtime_database',
            'user_id': USER_ID
        }
        
        # Firestore의 commands 컬렉션에 문서 추가
        doc_ref = db_firestore.collection('commands').add(firestore_data)
        print(f"✅ Firestore commands 컬렉션에 데이터 추가 완료:")
        print(f"   문서 ID: {doc_ref[1].id}")
        print(f"   데이터: {json.dumps(firestore_data, ensure_ascii=False, indent=2, default=str)}")
        
        return doc_ref[1].id
        
    except Exception as e:
        print(f"❌ Firestore에 데이터 추가 실패: {e}")
        return None

def delete_from_realtime_database(event_path):
    """Realtime Database에서 이벤트 삭제"""
    try:
        # 전체 경로 구성 (pc_commands/{PC_ID}/{event_path})
        full_path = f"pc_commands/{PC_ID}/{event_path}"
        
        # Realtime Database에서 해당 경로의 데이터 삭제
        ref.child(full_path).delete()
        print(f"✅ Realtime Database에서 데이터 삭제 완료:")
        print(f"   삭제된 경로: {full_path}")
        
        return True
        
    except Exception as e:
        print(f"❌ Realtime Database에서 데이터 삭제 실패: {e}")
        return False

# 리스너 함수
def on_snapshot(event):
    print("---------------------------------------------")
    print("새로운 메시지 감지!")
    print(f"이벤트 유형: {event.event_type}")
    print(f"경로: {event.path}")
    print(f"데이터: {event.data}")
    
    try:
        # event.data가 유효하고, 예상하는 형식인지 확인
        if event.data is not None and event.path is not None and event.path != "/":
            print(f"처리할 이벤트 데이터: {event.data}")
            
            # 1. Firestore의 commands 컬렉션에 이벤트 추가
            firestore_doc_id = add_to_firestore_commands(event.data, event.path)
            
            if firestore_doc_id:
                # 2. Firestore 저장이 성공하면 Realtime Database에서 이벤트 삭제
                delete_success = delete_from_realtime_database(event.path)
                
                if delete_success:
                    print(f"✅ 이벤트 처리 완료: Firestore 저장 및 Realtime Database 삭제 성공")
                else:
                    print(f"⚠️ 이벤트 처리 부분 완료: Firestore 저장 성공, Realtime Database 삭제 실패")
            else:
                print(f"❌ 이벤트 처리 실패: Firestore 저장 실패")
        else:
            print("유효하지 않은 이벤트 데이터입니다. 처리를 건너뜁니다.")
            
    except Exception as e:
        print(f"이벤트 처리 중 오류 발생: {e}")

def main():
    print(f"=== 인증된 PC 클라이언트 {PC_ID} ===")
    
    # 1. 사용자 권한 설정 (최초 1회만 실행)
    print("1. 사용자 권한 설정 중...")
    if not setup_user_permissions(USER_ID, [PC_ID]):
        print("사용자 권한 설정에 실패했습니다.")
        return
    
    # 2. 커스텀 토큰 생성
    print("2. 인증 토큰 생성 중...")
    additional_claims = {
        'pc_id': PC_ID,
        'role': 'pc_client'
    }
    custom_token = create_custom_token(USER_ID, additional_claims)
    
    if not custom_token:
        print("인증 토큰 생성에 실패했습니다.")
        return
    
    # 3. 사용자 권한 확인
    print("3. 사용자 권한 확인 중...")
    if not check_user_permissions(USER_ID, PC_ID):
        print("사용자 권한 확인에 실패했습니다.")
        return
    
    # 4. 리스너 설정
    print("4. 리스너 설정 중...")
    try:
        print(f"리스너를 설정합니다: pc_commands/{PC_ID}")
        ref.child('pc_commands').child(PC_ID).listen(on_snapshot)
        print("리스너가 성공적으로 설정되었습니다.")
        
        # 5. 메인 루프
        print("메시지 대기 중... (Ctrl+C로 종료)")
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n클라이언트 종료.")
    except Exception as e:
        print(f"리스너 설정 중 오류 발생: {e}")
        print("Firebase 보안 규칙을 확인해주세요.")

if __name__ == "__main__":
    main()
