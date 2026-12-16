# Expense approvals in Django admin

Use Python 3.12 on macOS or Linux. From this directory run

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py shell < seed.py
# Optional offline receipt check
OLLAMA_MODEL= python manage.py shell < advise.py
python manage.py test
python manage.py runserver
```

Open http://127.0.0.1:8000/admin/ as mia (Managers) or fin (Finance).
Both passwords are demo. Use this project locally with fictional data only.
The seed script creates two submitted claims and runs once per fresh database.
Approve the taxi as mia. Refer the hotel as mia, then reject it as fin.

The advice script uses canned totals by default. To try a running local
Ollama server, set OLLAMA_MODEL to an installed model name for that command.
Only submitted claims receive notes. Input is receipt text in USD.

## Reset

Stop the server and move demo.sqlite3 to an unused backup filename.
Run migrate, seed.py, advise.py and runserver again as above.

[Read the tutorial](https://docs.viewflow.io/articles/django_approval_workflow.html)
