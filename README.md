# JEB Incubator's web site

This documentation was created to provide access to the website of the brand *JEB Incubator*.

---

# Install the project

To access the website, you need to have *git*, *python*, and *pip*.

Use the command in the file JEB/ :
```
pip install -r requirements.txt
```

Execute these different commands to start the server and launch the web page.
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
python manage.py runserver
```

---

# Import the data into the database 

1. Create a file *.env* :

Linux
```
touch .env
```

2. In the .env file, there are two lines :

```
API_BASE_URL=https://api.JEB-Incubator.com/
API_KEY=token
```

(replace the word “token” with your token)

3. Run the command:
```
python manage.py sync_api_data
```
