from flask import Flask, request, jsonify, session
from flask_cors import CORS
from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash
import datetime

app = Flask(__name__)
app.secret_key = "super_secret_key" # للـ Sessions (Section 2)
CORS(app) # عشان الريآكت يقدر يكلم البايثون

# 1. الاتصال بـ MongoDB (Section 2)
try:
    client = MongoClient('mongodb://localhost:27017/')
    db = client['network_security_db']
    users_collection = db['users']
    print("Connected to MongoDB successfully!")
except Exception as e:
    print(f"Error connecting to MongoDB: {e}")

# 2. Route لإنشاء مستخدم (عشان تجربي بيه - Registration)
@app.route('/register', methods=['POST'])
def register():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    role = data.get('role', 'user') # Default role is user (Section 1 - RBAC)

    # تشفير الباسورد قبل تخزينها (Section 3 - Hashing)
    hashed_pw = generate_password_hash(password)
    
    users_collection.insert_one({
        "email": email,
        "password": hashed_pw,
        "role": role
    })
    return jsonify({"message": "User registered successfully with Hashing!"})

# 3. Route الـ Login (Authentication)
@app.route('/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')

    user = users_collection.find_one({"email": email})

    # التحقق من الباسورد (Section 3)
    if user and check_password_hash(user['password'], password):
        # إنشاء جلسة (Section 2 - Session based auth)
        session['user_email'] = email
        return jsonify({
            "message": "Login successful",
            "role": user['role'] # إرجاع الدور لتطبيقه في الفرونت (Section 1 - RBAC)
        }), 200
    else:
        return jsonify({"message": "Invalid email or password"}), 401

if __name__ == '__main__':
    app.run(debug=True, port=5000)