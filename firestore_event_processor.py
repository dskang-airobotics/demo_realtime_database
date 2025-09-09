# Firestore와 Realtime Database를 연동하는 이벤트 처리 클라이언트
import firebase_admin
from firebase_admin import credentials, db, firestore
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
    
    # Realtime Database 참조
    rt_ref = db.reference()
    
    # Firestore 클라이언트 초기화
    db_firestore = firestore.client()
    print("Firestore 클라이언트가 성공적으로 초기화되었습니다.")
    
except Exception as e:
    print(f"Firebase 초기화 중 오류 발생: {e}")
    exit(1)

# PC 클라이언트 설정
PC_ID = "PC-001"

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
            'source': 'realtime_database'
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
        rt_ref.child(full_path).delete()
        print(f"✅ Realtime Database에서 데이터 삭제 완료:")
        print(f"   삭제된 경로: {full_path}")
        
        return True
        
    except Exception as e:
        print(f"❌ Realtime Database에서 데이터 삭제 실패: {e}")
        return False

def on_snapshot(event):
    """Realtime Database 이벤트 리스너"""
    print("---------------------------------------------")
    print("새로운 이벤트 감지!")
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
    print(f"=== Firestore 이벤트 처리 클라이언트 {PC_ID} ===")
    
    # 2. 리스너 설정
    print("2. Realtime Database 리스너 설정 중...")
    try:
        print(f"리스너를 설정합니다: commands/{PC_ID}")
        rt_ref.child('commands').child(PC_ID).listen(on_snapshot)
        print("리스너가 성공적으로 설정되었습니다.")
        
        # 3. 메인 루프
        print("이벤트 대기 중... (Ctrl+C로 종료)")
        print("이벤트가 발생하면 Firestore에 저장하고 Realtime Database에서 삭제합니다.")
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n클라이언트 종료.")
    except Exception as e:
        print(f"리스너 설정 중 오류 발생: {e}")
        print("Firebase 보안 규칙을 확인해주세요.")

if __name__ == "__main__":
    main()
