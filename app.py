# backend/app.py
from flask import Flask, request, jsonify, send_from_directory
import sqlite3
from datetime import datetime
import os
from flask_cors import CORS

DB = 'packets.db'
app = Flask(__name__, static_folder="static")
CORS(app)

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS packets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts TEXT,
            src TEXT,
            dst TEXT,
            sport INTEGER,
            dport INTEGER,
            proto TEXT,
            summary TEXT
        )
    ''')
    conn.commit()
    conn.close()

@app.route('/packets', methods=['POST'])
def receive_packet():
    data = request.get_json()
    if not data:
        return jsonify({"error": "no json"}), 400
    ts = data.get('ts', datetime.utcnow().isoformat())
    src = data.get('src')
    dst = data.get('dst')
    sport = data.get('sport')
    dport = data.get('dport')
    proto = data.get('proto')
    summary = data.get('summary', '')
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('INSERT INTO packets (ts, src, dst, sport, dport, proto, summary) VALUES (?,?,?,?,?,?,?)',
              (ts, src, dst, sport, dport, proto, summary))
    conn.commit()
    conn.close()
    return jsonify({"status": "ok"}), 201

@app.route('/packets', methods=['GET'])
def list_packets():
    limit = int(request.args.get('limit', 200))
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('SELECT id, ts, src, dst, sport, dport, proto, summary FROM packets ORDER BY id DESC LIMIT ?', (limit,))
    rows = c.fetchall()
    conn.close()
    packets = [
        {"id": r[0], "ts": r[1], "src": r[2], "dst": r[3], "sport": r[4], "dport": r[5], "proto": r[6], "summary": r[7]}
        for r in rows
    ]
    return jsonify(packets)

# Serve frontend
@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

if __name__ == '__main__':
    init_db()
    # Para desarrollo: debug True, en producción usar gunicorn/uWSGI + Nginx
    app.run(host='0.0.0.0', port=5000, debug=True)
