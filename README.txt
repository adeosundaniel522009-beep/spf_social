Success People Family - run it on your computer

1. Install Python from python.org (on Windows, tick "Add Python to PATH").
2. Unzip, then in VS Code choose File > Open Folder and pick the folder with manage.py.
3. Open Terminal > New Terminal and run these one at a time:

   python -m pip install -r requirements.txt
   python manage.py makemigrations social
   python manage.py migrate
   python manage.py createsuperuser     (this is your ONE admin)
   python manage.py runserver

4. Open http://127.0.0.1:8000  (admin page: http://127.0.0.1:8000/admin)

On Mac, type python3 instead of python.
This version is for testing on your own computer, not yet for the public internet.
