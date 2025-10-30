from flask import Flask, request, redirect, render_template, make_response
import base64
import json
import os

app = Flask(__name__)

FLAG = open(os.path.join(os.path.dirname(__file__), "flag.txt")).read().strip()

@app.route('/')
def index():
    user_cookie = request.cookies.get('user')
    if not user_cookie:
        resp = make_response(render_template('index.html'))
        cookie_value = base64.b64encode(json.dumps({"username": "guest", "admin": False}).encode()).decode()
        resp.set_cookie('user', cookie_value)
        return resp
    try:
        decoded = base64.b64decode(user_cookie)
        user_data = json.loads(decoded)
        if user_data.get("admin") == True:
            return render_template('admin.html', flag=FLAG)
        else:
            return render_template('index.html', user=user_data.get("username"))
    except Exception as e:
        return f"Error decoding cookie: {e}"

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username', '')
    if username == "admin":
        return "Admins can’t log in from here!"
    resp = make_response(redirect('/'))
    cookie_value = base64.b64encode(json.dumps({"username": username, "admin": False}).encode()).decode()
    resp.set_cookie('user', cookie_value)
    return resp

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
