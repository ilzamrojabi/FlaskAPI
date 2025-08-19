from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager, create_access_token, jwt_required

# Inisialisasi
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///data.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = "secret-key-123"

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
jwt = JWTManager(app)

# Model User
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

# Model SIswa
class Siswa(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(100), nullable=False)
    umur = db.Column(db.Integer, nullable=False)
    alamat = db.Column(db.String(200), nullable=False)

# Auth
@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    hashed_pw = bcrypt.generate_password_hash(data['password']).decode('utf-8')
    new_user = User(username=data['username'], password=hashed_pw)
    db.session.add(new_user)
    db.session.commit()
    return jsonify({"msg": "User berhasil register"}), 201

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(username=data['username']).first()
    if user and bcrypt.check_password_hash(user.password, data['password']):
        token = create_access_token(identity=user.username)
        return jsonify({"token": token}), 200
    return jsonify({"msg": "Username atau password salah"}), 401

# CRUD SISWA
@app.route('/siswa', methods=['POST'])
@jwt_required()
def tambah_siswa():
    data = request.get_json()
    new_siswa = Siswa(nama=data['nama'], umur=data['umur'], alamat=data['alamat'])
    db.session.add(new_siswa)
    db.session.commit()
    return jsonify({"msg": "Siswa berhasil ditambahkan"}), 201

@app.route('/siswa', methods=['GET'])
@jwt_required()
def get_siswa():
    siswa_list = Siswa.query.all()
    output = [{"id": s.id, "nama": s.nama, "umur": s.umur, "alamat": s.alamat} for s in siswa_list]
    return jsonify(output)

@app.route('/siswa/<int:id>', methods=['PUT'])
@jwt_required()
def update_siswa(id):
    siswa = Siswa.query.get_or_404(id)
    data = request.get_json()
    siswa.nama = data.get('nama', siswa.nama)
    siswa.umur = data.get('umur', siswa.umur)
    siswa.alamat = data.get('alamat', siswa.alamat)
    db.session.commit()
    return jsonify({"msg": "Siswa berhasil diupdate"})

@app.route('/siswa/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_siswa(id):
    siswa = Siswa.query.get_or_404(id)
    db.session.delete(siswa)
    db.session.commit()
    return jsonify({"msg": "Siswa berhasil dihapus"})

# Main
if __name__ == '__main__':
    with app.app_context():
        db.create_all() # bikin tabel otomatis
    app.run(debug=True)