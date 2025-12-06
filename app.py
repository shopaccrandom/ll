from flask import Flask, request, render_template, redirect, url_for, session
import json
import os
import ipaddress

app = Flask(__name__)
app.secret_key = 'secret'

ips_file = 'ips.json'

def load_ips():
    if os.path.exists(ips_file):
        with open(ips_file) as f:
            return json.load(f)
    return []

def save_ips(ips):
    with open(ips_file, 'w') as f:
        json.dump(ips, f)

def get_network_ip(ip, cidr=8):
    try:
        network = ipaddress.ip_network(f"{ip}/{cidr}", strict=False)
        return str(network.network_address)
    except ValueError:
        return "Invalid IP"

def get_real_ip():
    if 'X-Forwarded-For' in request.headers:
        return request.headers['X-Forwarded-For'].split(',')[0].strip()
    return request.remote_addr

@app.route('/')
def index():
    ip = get_real_ip()
    ips = load_ips()
    if ip not in ips:
        ips.append(ip)
        save_ips(ips)
    return render_template('index.html', ip=ip)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username == 'admin' and password == 'admin':
            session['logged_in'] = True
            return redirect(url_for('admin'))
        else:
            return 'Invalid credentials'
    return render_template('login.html')

@app.route('/admin')
def admin():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    ips = load_ips()
    ip_data = [{'ip': ip, 'network': get_network_ip(ip)} for ip in ips]
    return render_template('admin.html', ip_data=ip_data)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)