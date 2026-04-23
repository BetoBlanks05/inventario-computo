from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from werkzeug.security import generate_password_hash
from models.models import db, Usuario

usuarios_bp = Blueprint('usuarios', __name__)

@usuarios_bp.route('/usuarios')
@login_required
def listar_usuarios():
    if current_user.rol != 'ADMIN':
        abort(403)
    usuarios = Usuario.query.all()
    return render_template('usuarios.html', usuarios=usuarios)

@usuarios_bp.route('/usuarios/nuevo', methods=['GET', 'POST'])
@login_required
def nuevo_usuario():
    if current_user.rol != 'ADMIN':
        abort(403)
    if request.method == 'POST':
        nombre = request.form['nombre']
        matricula = request.form['matricula']
        password = request.form['password']
        rol = request.form['rol']

        existente = Usuario.query.filter_by(matricula=matricula).first()
        if existente:
            flash("Esa matrícula ya está registrada")
            return redirect(url_for('usuarios.nuevo_usuario'))

        nuevo = Usuario(
            nombre=nombre,
            matricula=matricula,
            password=generate_password_hash(password),
            rol=rol
        )
        db.session.add(nuevo)
        db.session.commit()
        flash("Usuario agregado correctamente")
        return redirect(url_for('usuarios.listar_usuarios'))
    return render_template('nuevo_usuario.html')

@usuarios_bp.route('/usuarios/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar_usuario(id):
    if current_user.rol != 'ADMIN':
        abort(403)

    usuario = Usuario.query.get_or_404(id)

    if request.method == 'POST':
        usuario.nombre = request.form['nombre']
        usuario.matricula = request.form['matricula']
        usuario.rol = request.form['rol']
        db.session.commit()
        flash("Usuario actualizado")
        return redirect(url_for('usuarios.listar_usuarios'))
    return render_template('editar.html', usuario=usuario)
