from flask import Flask, render_template, redirect, url_for
from extensions import db, login_manager
from flask_login import login_required, current_user
from models.models import Usuario
from models.models import Equipo, Inventario

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'clave_secreta_segura'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:200999@localhost/INVENTARIO_COMPUTO'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SESSION_PERMANENT'] = False

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'

    @login_manager.user_loader
    def load_user(user_id):
        return Usuario.query.get(int(user_id))

    from routes.auth import auth_bp
    from routes.usuarios import usuarios_bp
    from routes.equipos import equipos_bp
    from routes.inventario import inventario_bp
    from routes.movimientos import movimientos_bp
    from routes.historial import historial_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(usuarios_bp)
    app.register_blueprint(equipos_bp)
    app.register_blueprint(inventario_bp)
    app.register_blueprint(movimientos_bp)
    app.register_blueprint(historial_bp)

    @app.route('/')
    def home():
        if current_user.is_authenticated:
            if current_user.rol == 'ADMIN':
                return redirect(url_for('admin_dashboard'))
            elif current_user.rol == 'AUXILIAR':
                return redirect(url_for('user_dashboard'))
            elif current_user.rol == 'VISITANTE':
                return redirect(url_for('inventario.listar_inventario'))
        return render_template('home.html')

    @app.route('/admin')
    @login_required
    def admin_dashboard():
        if current_user.rol != 'ADMIN':
            return "Acceso denegado", 403

        equipos_count = db.session.query(Equipo).count()
        inventario_count = db.session.query(Inventario).count()

        return render_template('admin_dashboard.html',
                            user=current_user,
                            equipos_count=equipos_count,
                            inventario_count=inventario_count)


    @app.route('/user')
    @login_required
    def user_dashboard():
        if current_user.rol != 'AUXILIAR':
            return "Acceso denegado", 403
        return render_template('user_dashboard.html', user=current_user)

    return app

    @app.route('/visitante')
    @login_required
    def visitante_dashboard():
        if current_user.rol != 'VISITANTE':
            return "Acceso denegado", 403
        return redirect(url_for('inventario.listar_inventario'))

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        db.create_all()
    app.run(debug=True)
