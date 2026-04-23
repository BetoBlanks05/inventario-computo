from flask import Blueprint, render_template
from flask_login import current_user, login_required
from models.models import db, Equipo, Laboratorio, Usuario, HistorialMovimiento
from datetime import datetime
from sqlalchemy import text
from sqlalchemy.orm import aliased


historial_bp = Blueprint('historial', __name__)

@historial_bp.route('/historial')
@login_required
def ver_historial():
    if current_user.rol not in ['ADMIN', 'AUXILIAR']: 
        return "Acceso denegado", 403

    Origen = aliased(Laboratorio)
    Destino = aliased(Laboratorio)

    movimientos = db.session.query(
        HistorialMovimiento,
        Equipo,
        Origen,
        Destino,
        Usuario
    )\
    .join(Equipo, HistorialMovimiento.id_equipo == Equipo.id_equipo)\
    .join(Origen, HistorialMovimiento.id_origen == Origen.id_laboratorio)\
    .join(Destino, HistorialMovimiento.id_destino == Destino.id_laboratorio)\
    .join(Usuario, HistorialMovimiento.id_usuario == Usuario.id_usuario)\
    .all()

    return render_template('historial.html', movimientos=movimientos)




@historial_bp.route('/historial/exportar')
@login_required
def exportar_historial():
    if current_user.rol not in ['ADMIN', 'AUXILIAR']:
        return "Acceso denegado", 403

    # Consulta a la vista
    query = db.session.execute(text("SELECT * FROM vw_historial_completo"))
    rows = query.fetchall()

    # Convertir a DataFrame
    import pandas as pd
    df = pd.DataFrame(rows, columns=query.keys())

    # Crear archivo Excel con formato
    from io import BytesIO
    output = BytesIO()

    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Historial')

        # Acceder al workbook y worksheet
        workbook = writer.book
        worksheet = writer.sheets['Historial']

        # Negrita en encabezados
        from openpyxl.styles import Font
        for cell in worksheet[1]:
            cell.font = Font(bold=True)

        # Ajuste de ancho de columnas
        for column_cells in worksheet.columns:
            length = max(len(str(cell.value)) if cell.value else 0 for cell in column_cells)
            worksheet.column_dimensions[column_cells[0].column_letter].width = length + 2

        # Congelar fila superior
        worksheet.freeze_panes = 'A2'

        # Activar filtros
        worksheet.auto_filter.ref = worksheet.dimensions

    output.seek(0)

    # Nombre dinámico con fecha y hora
    from datetime import datetime
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"historial_{timestamp}.xlsx"

    # Enviar archivo como descarga
    from flask import send_file
    return send_file(
        output,
        as_attachment=True,
        download_name=filename,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

