from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models.models import db, Inventario, Equipo, Laboratorio

inventario_bp = Blueprint('inventario', __name__)

# Listar inventario
@inventario_bp.route('/inventario')
@login_required
def listar_inventario():
    inventario = db.session.query(Inventario, Equipo, Laboratorio)\
        .join(Equipo, Inventario.id_equipo == Equipo.id_equipo)\
        .join(Laboratorio, Inventario.id_laboratorio == Laboratorio.id_laboratorio)\
        .all()
    return render_template('inventario.html', inventario=inventario)

# Crear registro de inventario
@inventario_bp.route('/inventario/nuevo', methods=['GET', 'POST'])
@login_required
def nuevo_inventario():
    if current_user.rol != 'ADMIN':
        return "Acceso denegado", 403
    if request.method == 'POST':
        id_equipo = request.form['id_equipo']
        id_laboratorio = request.form['id_laboratorio']
        cantidad = request.form['cantidad']
        nuevo = Inventario(id_equipo=id_equipo, id_laboratorio=id_laboratorio, cantidad=cantidad)
        db.session.add(nuevo)
        db.session.commit()
        flash("Inventario agregado correctamente")
        return redirect(url_for('inventario.listar_inventario'))

    equipos = Equipo.query.all()
    laboratorios = Laboratorio.query.all()
    return render_template('nuevo_inventario.html', equipos=equipos, laboratorios=laboratorios)

# Editar inventario
@inventario_bp.route('/inventario/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar_inventario(id):
    if current_user.rol != 'ADMIN':
        return "Acceso denegado", 403
    inv = Inventario.query.get_or_404(id)
    if request.method == 'POST':
        inv.id_equipo = request.form['id_equipo']
        inv.id_laboratorio = request.form['id_laboratorio']
        inv.cantidad = request.form['cantidad']
        db.session.commit()
        flash("Inventario actualizado")
        return redirect(url_for('inventario.listar_inventario'))

    equipos = Equipo.query.all()
    laboratorios = Laboratorio.query.all()
    return render_template('editar_inventario.html', inv=inv, equipos=equipos, laboratorios=laboratorios)

# Eliminar inventario
@inventario_bp.route('/inventario/eliminar/<int:id>', methods=['POST'])
@login_required
def eliminar_inventario(id):
    if current_user.rol != 'ADMIN':
        return "Acceso denegado", 403
    inv = Inventario.query.get_or_404(id)
    db.session.delete(inv)
    db.session.commit()
    flash("Inventario eliminado")
    return redirect(url_for('inventario.listar_inventario'))
