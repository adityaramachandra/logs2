from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import datetime
import time

app = Flask(__name__)
CORS(app)

# Store logs in memory
server_logs = []

@app.before_request
def log_request_info():
    # Store the start time to calculate duration
    request.start_time = time.time()

@app.after_request
def after_request(response):
    # Capture request details
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ip_address = request.remote_addr
    # Port is usually not directly available from request.remote_addr if behind a proxy, 
    # but request.environ.get('REMOTE_PORT') works for local/direct connections.
    port = request.environ.get('REMOTE_PORT', 'N/A')
    method = request.method
    path = request.path
    status_code = response.status_code
    duration = round((time.time() - request.start_time) * 1000, 2) # in ms

    log_entry = {
        "timestamp": timestamp,
        "ip": ip_address,
        "port": port,
        "method": method,
        "path": path,
        "status": status_code,
        "duration": duration,
        "success": 200 <= status_code < 400
    }
    
    # Prepend to logs (newest first)
    server_logs.insert(0, log_entry)
    
    # Keep only last 100 logs
    if len(server_logs) > 100:
        server_logs.pop()
        
    return response

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/logs')
def get_logs():
    return jsonify(server_logs)

@app.route('/api/test/success')
def test_success():
    return jsonify({"message": "Operation successful"}), 200

@app.route('/api/test/failure')
def test_failure():
    return jsonify({"error": "Internal Server Error"}), 500

@app.route('/api/test/forbidden')
def test_forbidden():
    return jsonify({"error": "Forbidden"}), 403

@app.route('/api/test/notfound')
def test_notfound():
    return jsonify({"error": "Resource not found"}), 404

if __name__ == '__main__':
    print("Server starting on http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
