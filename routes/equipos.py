from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models.models import db, Usuario, Equipo, Categoria, Estado, Campus

equipos_bp = Blueprint('equipos', __name__)

# Listar equipos
@equipos_bp.route('/equipos')
@login_required
def listar_equipos():
    if current_user.rol != 'ADMIN':
        return "Acceso denegado", 403
    equipos = Equipo.query.all()
    return render_template('equipos.html', equipos=equipos)

# Crear equipo
@equipos_bp.route('/equipos/nuevo', methods=['GET', 'POST'])
@login_required
def nuevo_equipo():
    if current_user.rol != 'ADMIN':
        return "Acceso denegado", 403
    if request.method == 'POST':
        codigo = request.form['codigo']
        marca = request.form['marca']
        modelo = request.form['modelo']
        serie = request.form['serie']
        id_categoria = request.form['id_categoria']
        id_estado = request.form['id_estado']
        id_campus = request.form['id_campus']

        nuevo = Equipo(
            codigo=codigo, marca=marca, modelo=modelo, serie=serie,
            id_categoria=id_categoria, id_estado=id_estado, id_campus=id_campus
        )
        db.session.add(nuevo)
        db.session.commit()
        flash("Equipo agregado correctamente")
        return redirect(url_for('equipos.listar_equipos'))

    categorias = Categoria.query.all()
    estados = Estado.query.all()
    campus = Campus.query.all()
    return render_template('nuevo_equipo.html', categorias=categorias, estados=estados, campus=campus)

# Editar equipo
@equipos_bp.route('/equipos/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar_equipo(id):
    if current_user.rol != 'ADMIN':
        return "Acceso denegado", 403
    equipo = Equipo.query.get_or_404(id)
    if request.method == 'POST':
        equipo.codigo = request.form['codigo']
        equipo.marca = request.form['marca']
        equipo.modelo = request.form['modelo']
        equipo.serie = request.form['serie']
        equipo.id_categoria = request.form['id_categoria']
        equipo.id_estado = request.form['id_estado']
        equipo.id_campus = request.form['id_campus']
        db.session.commit()
        flash("Equipo actualizado")
        return redirect(url_for('equipos.listar_equipos'))

    categorias = Categoria.query.all()
    estados = Estado.query.all()
    campus = Campus.query.all()
    return render_template('editar_equipo.html', equipo=equipo, categorias=categorias, estados=estados, campus=campus)

# eliminar/inactivo
@equipos_bp.route('/equipos/eliminar/<int:id>', methods=['POST'])
@login_required
def eliminar_equipo(id):
    if current_user.rol != 'ADMIN':
        return "Acceso denegado", 403
    equipo = Equipo.query.get_or_404(id)

    estado_inactivo = Estado.query.filter_by(nombre="Inactivo").first()
    if estado_inactivo:
        equipo.id_estado = estado_inactivo.id_estado
        db.session.commit()
        flash("Equipo marcado como inactivo")
    else:
        flash("No existe un estado 'Inactivo' en la tabla ESTADOS")

    return redirect(url_for('equipos.listar_equipos'))

