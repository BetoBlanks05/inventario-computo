from flask import Blueprint, render_template, request, redirect, url_for, flash, session, make_response
from flask_login import login_user, logout_user
from werkzeug.security import generate_password_hash, check_password_hash
from models.models import Usuario
from extensions import db

auth_bp = Blueprint('auth', __name__)

# Clave secreta
SECRET_ADMIN_KEY = "0d10_uvM!"

# --- LOGIN ---
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        matricula = request.form['matricula']
        password = request.form['password']

        user = Usuario.query.filter_by(matricula=matricula).first()
        if user and check_password_hash(user.password, password):
            login_user(user, remember=False)
            flash("Sesión iniciada correctamente")
            if user.rol == 'ADMIN':
                return redirect(url_for('admin_dashboard'))
            elif user.rol == 'AUXILIAR':
                return redirect(url_for('user_dashboard'))
            elif user.rol == 'VISITANTE':
                return redirect(url_for('inventario.listar_inventario'))
        else:
            flash("Matrícula o contraseña incorrecta")
            return redirect(url_for('auth.login'))
    return render_template('login.html')


# --- LOGOUT ---
@auth_bp.route('/logout')
def logout():
    logout_user()
    session.clear()

    resp = make_response(redirect(url_for('home')))
    resp.set_cookie('session', '', expires=0)
    flash("👋 Sesión cerrada")
    return resp


# --- REGISTRO ADMIN ---
@auth_bp.route('/register_admin', methods=['GET', 'POST'])
def register_admin():
    if request.method == 'POST':
        nombre = request.form['nombre']
        matricula = request.form['matricula']
        password = request.form['password']
        secret_key = request.form['secret_key']

        if secret_key != SECRET_ADMIN_KEY:
            flash("Clave secreta incorrecta")
            return redirect(url_for('auth.register_admin'))

        existente = Usuario.query.filter_by(matricula=matricula).first()
        if existente:
            flash("Esa matrícula ya está registrada")
            return redirect(url_for('auth.register_admin'))

        admin = Usuario(
            nombre=nombre,
            matricula=matricula,
            password=generate_password_hash(password),
            rol="ADMIN"
        )
        db.session.add(admin)
        db.session.commit()
        flash("Admin creado correctamente, ahora inicia sesión")
        return redirect(url_for('auth.login'))

    return render_template('register_admin.html')
