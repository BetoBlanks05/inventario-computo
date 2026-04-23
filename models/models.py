from extensions import db
from flask_login import UserMixin

class Usuario(UserMixin, db.Model):
    __tablename__ = 'USUARIOS'

    id_usuario = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50))
    matricula = db.Column(db.String(20), unique=True)
    password = db.Column(db.String(255), nullable=False)
    rol = db.Column(db.Enum('ADMIN', 'AUXILIAR', 'VISITANTE'), nullable=False)

    def get_id(self):
        return str(self.id_usuario)

class Categoria(db.Model):
    __tablename__ = 'CATEGORIAS'
    id_categoria = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), nullable=False)

class Estado(db.Model):
    __tablename__ = 'ESTADOS'
    id_estado = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), nullable=False)

class Campus(db.Model):
    __tablename__ = 'CAMPUS'
    id_campus = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), nullable=False)

class Equipo(db.Model):
    __tablename__ = 'EQUIPOS'
    id_equipo = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(50), nullable=False)
    marca = db.Column(db.String(50))
    modelo = db.Column(db.String(50))
    serie = db.Column(db.String(50))
    id_categoria = db.Column(db.Integer, db.ForeignKey('CATEGORIAS.id_categoria'))
    id_estado = db.Column(db.Integer, db.ForeignKey('ESTADOS.id_estado'))
    id_campus = db.Column(db.Integer, db.ForeignKey('CAMPUS.id_campus'))
    categoria = db.relationship('Categoria', backref='equipos')
    estado = db.relationship('Estado', backref='equipos')
    campus = db.relationship('Campus', backref='equipos')


class Laboratorio(db.Model):
    __tablename__ = 'LABORATORIOS'
    id_laboratorio = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), nullable=False)
    sede = db.Column(db.String(50), nullable=False)

class Inventario(db.Model):
    __tablename__ = 'INVENTARIO'
    id_inventario = db.Column(db.Integer, primary_key=True)
    id_equipo = db.Column(db.Integer, db.ForeignKey('EQUIPOS.id_equipo'))
    id_laboratorio = db.Column(db.Integer, db.ForeignKey('LABORATORIOS.id_laboratorio'))
    cantidad = db.Column(db.Integer, nullable=False)

class HistorialMovimiento(db.Model):
    __tablename__ = 'HISTORIAL_MOVIMIENTOS'
    id_movimiento = db.Column(db.Integer, primary_key=True)
    id_equipo = db.Column(db.Integer, db.ForeignKey('EQUIPOS.id_equipo'))
    id_origen = db.Column(db.Integer, db.ForeignKey('LABORATORIOS.id_laboratorio'))
    id_destino = db.Column(db.Integer, db.ForeignKey('LABORATORIOS.id_laboratorio'))
    cantidad = db.Column(db.Integer)
    fecha = db.Column(db.DateTime)
    id_usuario = db.Column(db.Integer, db.ForeignKey('USUARIOS.id_usuario'))
