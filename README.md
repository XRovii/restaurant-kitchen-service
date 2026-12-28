# Restaurant Kitchen Service

A Django app for a restaurant kitchen: manage dishes, dish types, ingredients and cooks,
and assign cooks to dishes. Pages require login; creating and deleting cooks is for staff.

## Install

```bash
git clone https://github.com/XRovii/restaurant-kitchen-service.git
cd restaurant-kitchen-service
python -m venv venv
source venv/Scripts/activate  # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
cp .env.sample .env  # then set your own DJANGO_SECRET_KEY
```

## Run

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/

## Tests

python manage.py test

## Demo
## Live site

https://restaurant-kitchen-service-r1da.onrender.com/

Login: `user`, password: `user12345`

## AI usage

Most of the code was written with AI assistants (Claude and Gemini).
