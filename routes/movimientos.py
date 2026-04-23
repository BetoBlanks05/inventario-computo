from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models.models import db, Equipo, Laboratorio
from sqlalchemy import text

movimientos_bp = Blueprint('movimientos', __name__)

@movimientos_bp.route('/movimientos', methods=['GET', 'POST'])
@login_required
def mover_equipo():
    if current_user.rol != 'ADMIN':
        return "Acceso denegado", 403

    if request.method == 'POST':
        id_equipo = request.form['id_equipo']
        id_origen = request.form['id_origen']
        id_destino = request.form['id_destino']
        cantidad = request.form['cantidad']
        id_usuario = current_user.id_usuario

        # Llamada al procedimiento almacenado
        sql = text("CALL mover_equipo(:equipo, :origen, :destino, :cantidad, :usuario)")
        db.session.execute(sql, {
            'equipo': id_equipo,
            'origen': id_origen,
            'destino': id_destino,
            'cantidad': cantidad,
            'usuario': id_usuario
        })
        db.session.commit()
        flash("Movimiento realizado correctamente")
        return redirect(url_for('movimientos.mover_equipo'))

    equipos = Equipo.query.all()
    laboratorios = Laboratorio.query.all()
    return render_template('movimientos.html', equipos=equipos, laboratorios=laboratorios)
