# Flask를 사용한 API 서버 (PC에 명령 전송)
from flask import Flask, request, jsonify
import firebase_admin
from firebase_admin import credentials, db
import time
from datetime import datetime

app = Flask(__name__)

# Firebase 초기화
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

def send_to_pc(pc_id, data):
    """PC에 데이터 전송"""
    try:
        # 타임스탬프와 메타데이터 추가
        data['timestamp'] = datetime.now().isoformat()
        data['api_version'] = '1.0'
        
        # pc_commands/{PC_ID}에 데이터 저장
        pc_ref = ref.child('pc_commands').child(pc_id)
        new_ref = pc_ref.push()
        new_ref.set(data)
        
        return {
            'success': True,
            'command_id': new_ref.key,
            'pc_id': pc_id,
            'timestamp': data['timestamp']
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

@app.route('/')
def home():
    """홈페이지"""
    return jsonify({
        'message': 'PC 명령 전송 API 서버',
        'version': '1.0',
        'endpoints': {
            'POST /send/<pc_id>': 'PC에 명령 전송',
            'GET /status': '서버 상태 확인'
        }
    })

@app.route('/status')
def status():
    """서버 상태 확인"""
    return jsonify({
        'status': 'running',
        'timestamp': datetime.now().isoformat(),
        'firebase_connected': True
    })

@app.route('/send/<pc_id>', methods=['POST'])
def send_command(pc_id):
    """PC에 명령 전송"""
    try:
        # JSON 데이터 받기
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'JSON 데이터가 필요합니다.'
            }), 400
        
        # PC에 데이터 전송
        result = send_to_pc(pc_id, data)
        
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/send/<pc_id>/message', methods=['POST'])
def send_message(pc_id):
    """PC에 간단한 메시지 전송"""
    try:
        data = request.get_json()
        message = data.get('message', '')
        
        if not message:
            return jsonify({
                'success': False,
                'error': '메시지 내용이 필요합니다.'
            }), 400
        
        command_data = {
            'type': 'message',
            'content': message,
            'priority': data.get('priority', 'normal')
        }
        
        result = send_to_pc(pc_id, command_data)
        
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/send/<pc_id>/system', methods=['POST'])
def send_system_command(pc_id):
    """PC에 시스템 명령 전송"""
    try:
        data = request.get_json()
        command = data.get('command', '')
        
        if not command:
            return jsonify({
                'success': False,
                'error': '시스템 명령이 필요합니다.'
            }), 400
        
        command_data = {
            'type': 'system_command',
            'command': command,
            'parameters': data.get('parameters', {}),
            'priority': data.get('priority', 'high')
        }
        
        result = send_to_pc(pc_id, command_data)
        
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    print("API 서버 시작 중...")
    print("사용 가능한 엔드포인트:")
    print("  GET  / - 홈페이지")
    print("  GET  /status - 서버 상태")
    print("  POST /send/<pc_id> - PC에 명령 전송")
    print("  POST /send/<pc_id>/message - PC에 메시지 전송")
    print("  POST /send/<pc_id>/system - PC에 시스템 명령 전송")
    print()
    print("예시:")
    print("  curl -X POST http://localhost:5000/send/PC-001/message \\")
    print("       -H 'Content-Type: application/json' \\")
    print("       -d '{\"message\": \"안녕하세요!\"}'")
    print()
    
    app.run(debug=True, host='0.0.0.0', port=5000)
