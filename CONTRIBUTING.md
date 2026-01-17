Installation Steps

Clone the repository:

bash   git clone https://github.com/YOUR_USERNAME/Myproject.git
   cd Myproject

Install dependencies using uv:

bash   uv pip install -r requirements.txt

Set up environment variables:

bash   # Create a .env file (optional)
   cp .env.example .env

Run migrations:

bash   uv run python manage.py migrate

Create a superuser (optional):

bash   uv run python manage.py createsuperuser

Run the development server:

bash   uv run python manage.py runserver