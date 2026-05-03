from http.server import HTTPServer, BaseHTTPRequestHandler
import socketserver
import json
import os
import urllib.parse
from datetime import datetime

PORT = 8080
FOLDER = os.path.dirname(os.path.abspath(__file__))

USERS_FILE = os.path.join(FOLDER, 'users.json')

def load_users():
    try:
        with open(USERS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return {}

def save_users(users):
    with open(USERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(users, f, indent=4, ensure_ascii=False)

class Handler(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def do_GET(self):
        # Statik fayllarga xizmat ko'rsatish
        path = self.path.strip('/')
        if not path:
            path = 'intex.html'
        
        file_path = os.path.join(FOLDER, path)
        if os.path.exists(file_path) and os.path.isfile(file_path):
            self.send_response(200)
            if path.endswith('.html'):
                self.send_header('Content-type', 'text/html; charset=utf-8')
            elif path.endswith('.js'):
                self.send_header('Content-type', 'application/javascript')
            elif path.endswith('.css'):
                self.send_header('Content-type', 'text/css')
            elif path.endswith('.json'):
                self.send_header('Content-type', 'application/json; charset=utf-8')
            self.end_headers()
            with open(file_path, 'rb') as f:
                self.wfile.write(f.read())
        else:
            self.send_error(404, 'Fayl topilmadi')

    def do_POST(self):
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        
        # CORS headers
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Content-type', 'application/json; charset=utf-8')
        self.end_headers()
        
        if path == '/api/topup':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            username = data.get('username', '').strip()
            transfer_type = data.get('type', 'username')
            
            users = load_users()
            
            user_id = None
            if transfer_type == 'id':
                user_id = username
            else:
                # Username orqali qidirish
                for uid, uinfo in users.items():
                    if uinfo.get('name', '').lower() == username.lower():
                        user_id = uid
                        break
            
            if not user_id or user_id not in users:
                self.wfile.write(json.dumps({
                    'success': False,
                    'error': 'Foydalanuvchi topilmadi!'
                }).encode('utf-8'))
                return
            
            # TODO: Haqiqiy to'lov tizimi ulanadi
            # Hozircha test uchun
            self.wfile.write(json.dumps({
                'success': True,
                'message': f"{username} ga 200,000 pul o'tkazildi!"
            }).encode('utf-8'))
            return
        
        elif path == '/api/transfer':
            # intex.html dan aziko.html ga coin o'tkazish
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            from_user = data.get('from_user')
            to_user = data.get('to_user')
            amount = data.get('amount', 0)
            
            users = load_users()
            
            if from_user not in users or to_user not in users:
                self.wfile.write(json.dumps({
                    'success': False,
                    'error': 'Foydalanuvchi topilmadi!'
                }).encode('utf-8'))
                return
            
            if users[from_user].get('money', 0) < amount:
                self.wfile.write(json.dumps({
                    'success': False,
                    'error': 'Pul yetmaydi!'
                }).encode('utf-8'))
                return
            
            # Pul o'tkazish
            users[from_user]['money'] -= amount
            users[to_user]['money'] = users[to_user].get('money', 0) + amount
            
            save_users(users)
            
            self.wfile.write(json.dumps({
                'success': True,
                'message': f"{amount} coin o'tkazildi!"
            }).encode('utf-8'))
            return
        
        self.wfile.write(json.dumps({
            'success': False,
            'error': 'Noto''g''ri so''rov!'
        }).encode('utf-8'))

if __name__ == '__main__':
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        print(f"✅ Server ishga tushdi!")
        print(f"🌐 Manzil: http://localhost:{PORT}/intex.html")
        print(f"🎮 intex.html -> aziko.html coin o'tkazish tayyor")
        print(f"⛔ To'xtatish: Ctrl+C")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n❌ Server to'xtatildi!")
