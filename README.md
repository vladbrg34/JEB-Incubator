# Jeb indicator's web site

This documentation was created to provide access to the website of the brand *Jeb indicator*.

---

# Install the project

To access the website, you need to have *git*, *python*, and *pip*.

Use the command in the file JEB/ :
```
pip install -r requirements.txt
```

Execute this different command to start the server to launch the web page.

```
python manage.py makemigrations
```

```
python manage.py migrate
```

```
python manage.py createsuperuser # The email address must be a gmail.com address. The superuser is essential for the site to function properly.
```

```
python manage.py runserver # pour lancer le server
```

---

# import the data into the database 

1 Create a file *.env* :

Linux
```
touch .env
```

2 In the .env file, there are two lines. :

```
API_BASE_URL=https://api.jeb-incubator.com/
API_KEY=tocken
```

(replace the word “tocken” with your tocken)

3 Run the command:
```
python manage.py sync_api_data
```
