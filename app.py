from flask import Flask
from applications.database import db
from config import Config
from applications.models import *

app = None

def create_app():

    app = Flask(__name__)

    app.config.from_object(Config)

    db.init_app(app)

    app.app_context().push()

    return app


app = create_app()

from applications.controllers import *

if __name__ == "__main__":

    with app.app_context():

        db.create_all()

        admin_exists = User.query.filter_by(role='admin').first()

        if admin_exists is None:

            admin = User(
                username='Admin',
                email='admin@gmail.com',
                password='admin123',
                role='admin',
                is_approved=True,
                approval_status="Approved"
            )

            db.session.add(admin)
            db.session.commit()

    app.run(debug=True)

