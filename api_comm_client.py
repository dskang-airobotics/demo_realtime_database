# 'pip install firebase-admin' 으로 설치 필요
import firebase_admin
from firebase_admin import credentials
from firebase_admin import db, firestore  # firestore 추가

import time
import os
import json
from datetime import datetime

# Firebase Admin SDK 초기화
try:
    # 서비스 계정 키 파일 경로를 설정합니다.
    # Firebase 프로젝트 설정 -> 서비스 계정에서 다운로드 가능
    cred = credentials.Certificate("bmapp-e67d8-firebase-adminsdk-fbsvc-ae5c29d683.json")
    
    # Realtime Database의 URL을 지정합니다.
    database_url = "https://bmapp-e67d8-test.asia-southeast1.firebasedatabase.app/"
    
    print(f"Firebase 프로젝트 ID: {cred.project_id}")
    print(f"Database URL: {database_url}")
    
    # Firebase 앱이 이미 초기화되어 있는지 확인
    if not firebase_admin._apps:
        firebase_admin.initialize_app(cred, {'databaseURL': database_url})
        print("Firebase Admin SDK가 성공적으로 초기화되었습니다.")
    else:
        print("Firebase Admin SDK가 이미 초기화되어 있습니다.")
    
    # db 객체 생성 및 연결 테스트
    ref = db.reference('commands')
    print("Firebase Realtime Database에 연결되었습니다.")
    
    # Firestore 클라이언트 초기화 (bmapp-test 데이터베이스 지정)
    db_firestore = firestore.client(database_id='bmapp-test')
    print("Firestore 클라이언트가 성공적으로 초기화되었습니다. (데이터베이스: bmapp-test)")
    
except Exception as e:
    print(f"Firebase 초기화 중 오류 발생: {e}")
    print("다음을 확인해주세요:")
    print("1. Firebase 프로젝트에서 Realtime Database가 활성화되어 있는지")
    print("2. 서비스 계정 키 파일이 올바른지")
    print("3. Database URL이 정확한지")
    exit(1)

# PC 클라이언트의 고유 ID를 설정합니다.
PC_ID = "PC-001" # 이 ID는 API 서버와 동일해야 합니다.

print(f"PC 클라이언트 {PC_ID}이(가) 데이터베이스 변경을 감시합니다...")

# {
#   "command": "say_hello",
#   "args": ["World", "!"],
#   "timestamp": 1678886400
# }
def add_to_firestore_commands(event_data, event_path):
    """이벤트 데이터를 Firestore의 commands/PC_ID/event_path 구조에 추가"""
    try:
        # event_path에서 실제 ID 추출 (예: "command_123" -> "command_123")
        # event_path는 이미 Realtime Database의 ID를 포함하고 있음
        command_id = event_path.lstrip('/')  # 앞의 '/' 제거
        
        # Firestore의 commands/PC_ID/event_path 구조로 저장
        # commands/{PC_ID}/{command_id} 경로에 문서 저장
        doc_ref = db_firestore.collection('pc_commands').document(PC_ID).collection('commands').document(command_id)
        doc_ref.set(event_data)
        
        print(f"✅ Firestore commands/{PC_ID}/{command_id}에 데이터 추가 완료:")
        print(f"   문서 ID: {command_id}")
        print(f"   데이터: {json.dumps(event_data, ensure_ascii=False, indent=2, default=str)}")
        
        return command_id
        
    except Exception as e:
        print(f"❌ Firestore에 데이터 추가 실패: {e}")
        return None

def delete_from_realtime_database(event_path):
    """Realtime Database에서 이벤트 삭제"""
    try:
        # 전체 경로 구성 (commands/{PC_ID}/{event_path})
        command_id = event_path.lstrip('/')  # 앞의 '/' 제거
        full_path = f"commands/{PC_ID}/{command_id}"
        
        # Realtime Database에서 해당 경로의 데이터 삭제
        db.reference(full_path).delete()
        print(f"✅ Realtime Database에서 데이터 삭제 완료:")
        print(f"   삭제된 경로: {full_path}")
        
        return True
        
    except Exception as e:
        print(f"❌ Realtime Database에서 데이터 삭제 실패: {e}")
        return False

def on_snapshot(event):
    print("---------------------------------------------")
    print("새로운 메시지 감지! event.data:", event.data, type(event.data))
    print("새로운 메시지 감지! event.path:", event.path)
    print("새로운 메시지 감지! event.event_type:", event.event_type)

    try:
        # event.data가 유효하고, 예상하는 형식인지 확인
        if event.data is not None and event.path is not None and event.path != "/":
            # event.path는 리스너 경로(commands/PC-001)를 기준으로 하는 상대 경로입니다.
            
            # 메시지 데이터를 처리합니다.
            print(f"처리할 데이터: {event.data}")
            print(f"처리할 데이터 status: {event.data.get('status', '')}")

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
        print(f"메시지 처리 중 오류 발생: {e}")

# 리스너를 설정합니다.
try:
    print(f"리스너를 설정합니다: commands/{PC_ID}")
    ref.child(PC_ID).listen(on_snapshot)
    print("리스너가 성공적으로 설정되었습니다.")
except Exception as e:
    print(f"리스너 설정 중 오류 발생: {e}")
    print("Firebase Realtime Database 규칙을 확인해주세요.")
    exit(1)

# 애플리케이션이 종료되지 않도록 무한 루프를 실행합니다.
try:
    print("메시지 대기 중... (Ctrl+C로 종료)")
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("\n클라이언트 종료.")