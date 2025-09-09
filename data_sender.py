# PC-001에 데이터를 전송하는 스크립트
import firebase_admin
from firebase_admin import credentials, db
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

def send_command_to_pc(pc_id, command_data):
    """특정 PC에 명령 데이터 전송"""
    try:
        # 타임스탬프 추가
        command_data['timestamp'] = datetime.now().isoformat()
        command_data['sender'] = 'data_sender'
        
        # pc_commands/{PC_ID}에 데이터 저장
        pc_ref = ref.child('pc_commands').child(pc_id)
        new_command_ref = pc_ref.push()  # 자동 생성된 키로 저장
        new_command_ref.set(command_data)
        
        print(f"PC {pc_id}에 명령 전송 완료:")
        print(f"- 명령 ID: {new_command_ref.key}")
        print(f"- 데이터: {json.dumps(command_data, ensure_ascii=False, indent=2)}")
        
        return new_command_ref.key
        
    except Exception as e:
        print(f"명령 전송 중 오류 발생: {e}")
        return None

def send_simple_message(pc_id, message):
    """간단한 메시지 전송"""
    command_data = {
        'type': 'message',
        'content': message,
        'priority': 'normal'
    }
    return send_command_to_pc(pc_id, command_data)

def send_system_command(pc_id, command, parameters=None):
    """시스템 명령 전송"""
    command_data = {
        'type': 'system_command',
        'command': command,
        'parameters': parameters or {},
        'priority': 'high'
    }
    return send_command_to_pc(pc_id, command_data)

def send_file_command(pc_id, file_path, action='download'):
    """파일 관련 명령 전송"""
    command_data = {
        'type': 'file_command',
        'action': action,  # download, upload, delete, list
        'file_path': file_path,
        'priority': 'normal'
    }
    return send_command_to_pc(pc_id, command_data)

def send_custom_command(pc_id, command_type, data):
    """커스텀 명령 전송"""
    command_data = {
        'type': command_type,
        'data': data,
        'priority': 'normal'
    }
    return send_command_to_pc(pc_id, command_data)

# 사용 예시
if __name__ == "__main__":
    PC_ID = "PC-001"
    
    print("=== PC 명령 전송 시스템 ===")
    print(f"대상 PC: {PC_ID}")
    print()
    
    # 1. 간단한 메시지 전송
    print("1. 간단한 메시지 전송")
    send_simple_message(PC_ID, "안녕하세요! 테스트 메시지입니다.")
    print()
    
    # 2. 시스템 명령 전송
    print("2. 시스템 명령 전송")
    send_system_command(PC_ID, "restart", {"delay": 5})
    print()
    
    # 3. 파일 명령 전송
    print("3. 파일 명령 전송")
    send_file_command(PC_ID, "/home/user/test.txt", "download")
    print()
    
    # 4. 커스텀 명령 전송
    print("4. 커스텀 명령 전송")
    custom_data = {
        'action': 'update_config',
        'config': {
            'server_url': 'https://api.example.com',
            'timeout': 30
        }
    }
    send_custom_command(PC_ID, 'config_update', custom_data)
    print()
    
    # 5. 여러 명령 연속 전송
    print("5. 여러 명령 연속 전송")
    commands = [
        {"type": "message", "content": "첫 번째 명령"},
        {"type": "message", "content": "두 번째 명령"},
        {"type": "message", "content": "세 번째 명령"}
    ]
    
    for i, cmd in enumerate(commands, 1):
        print(f"  {i}번째 명령 전송 중...")
        send_command_to_pc(PC_ID, cmd)
        time.sleep(1)  # 1초 간격으로 전송
    
    print("\n모든 명령 전송 완료!")
