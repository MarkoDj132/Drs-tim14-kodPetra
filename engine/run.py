from multiprocessing import Process

from app import create_app
from app.extensions import socketio
from workers.email_worker import run as run_email_worker

# Napomena: create_app() mora biti ispod provere __main__, jer Windows pri pokretanju
# procesa ponovo učitava ovaj fajl. Za gunicorn se koristi "app:create_app()".
if __name__ == "__main__":
    app = create_app()
    Process(target=run_email_worker, daemon=True).start()  # zaseban proces za imejlove
    socketio.run(app, port=5000, debug=True, use_reloader=False, allow_unsafe_werkzeug=True)
