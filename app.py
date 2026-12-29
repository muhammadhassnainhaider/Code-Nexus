"""Car Pooling System - main file.

Three tiers (NFR8):
  presentation = HTML/CSS/JavaScript pages in the static folder
  application  = this Flask REST API (one Python file per feature)
  data         = SQLite database (database.py, schema.sql)

Run it with python app.py   then open http://localhost:5000
"""
import os

from flask import Flask, jsonify, send_from_directory

import database

# Only students with these email domains can register (FR2).
ALLOWED_DOMAINS = ["ucp.edu.pk", "umt.edu.pk", "lums.edu.pk", "pucit.edu.pk", "uet.edu.pk", "myport.ac.uk"]


def create_app(test_config=None):
    """Create and set up the Flask app. Tests pass their own settings."""
    app = Flask(__name__, static_folder="static")
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-change-me")
    app.config["DATABASE"] = os.path.join(app.root_path, "carpool.db")
    app.config["ALLOWED_DOMAINS"] = ALLOWED_DOMAINS
    if test_config:
        app.config.update(test_config)

    app.teardown_appcontext(database.close_db)

    # Each feature lives in its own file (a Flask "blueprint").
    import auth
    app.register_blueprint(auth.bp)
    # Feature blueprints: each owner adds their two lines below.
  
    import notifications
    app.register_blueprint(notifications.bp)
  
    import drivers
    app.register_blueprint(drivers.bp)

    import rides
    app.register_blueprint(rides.bp)

    import bookings
    app.register_blueprint(bookings.bp)

    import safety
    app.register_blueprint(safety.bp)

    @app.route("/")
    def home():
        return send_from_directory(app.static_folder, "index.html")

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error": "Not found"}), 404

    @app.cli.command("init-db")
    def init_db_command():
        """Create the database tables:  flask --app app init-db"""
        database.init_db()
        print("Database created.")

    return app


if __name__ == "__main__":
    application = create_app()
    if not os.path.exists(application.config["DATABASE"]):
        with application.app_context():
            database.init_db()
    application.run(debug=True)
