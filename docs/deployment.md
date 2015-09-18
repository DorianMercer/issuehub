# Deployment

    pip install -r requirements.txt
    gunicorn app:app -b 0.0.0.0:8000

Back up the SQLite file regularly.
