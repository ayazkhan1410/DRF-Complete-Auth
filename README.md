# Django REST Framework Authentication

This project is a complete implementation of an authentication system using Django REST Framework (DRF). It includes user registration, login, profile management, password change, and password reset functionalities.

## Features

- **User Registration**: Allows new users to register with an email and password.
- **User Login**: Authenticates users with JWT tokens.
- **Profile View**: Displays the authenticated user's profile information.
- **Password Change**: Allows authenticated users to change their password.
- **Password Reset**: Sends a password reset link to the user's email.

## Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/ayazkhan1410/DRF-Complete-Auth.git
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv env
   source env/bin/activate   # On Windows use `env\Scripts\activate`
   ```

3. **Install the required dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations:**
   ```bash
   python manage.py migrate
   ```

5. **Create a superuser:**
   ```bash
   python manage.py createsuperuser
   ```

6. **Set environment variables** in a `.env` file (never commit it):

   | Variable | Purpose |
   |---|---|
   | `DJANGO_SECRET_KEY` | Signs JWTs, sessions and reset links. Required when `DJANGO_DEBUG` is not `True` |
   | `DJANGO_DEBUG` | `True` by default for local use |
   | `DJANGO_ALLOWED_HOSTS` | Comma-separated host names |
   | `PASSWORD_RESET_URL` | Start of the reset link sent by email |
   | `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_FROM` | Email account for reset links |

7. **Run the tests:**
   ```bash
   python manage.py test
   ```

8. **Run the development server:**
   ```bash
   python manage.py runserver
   ```

## API Endpoints

### 1. Registration

- **URL**: `/api/user/register/`
- **Method**: `POST`
- **Request Body**: 
  ```json
  {
    "name": "Your Name",
    "email": "user@example.com",
    "password": "yourpassword@1",
    "password2": "yourpassword@1"
  }
  ```
- **Response**:
  - **201 Created**: Registration successful with a JWT token.
  - **400 Bad Request**: Validation errors.

### 2. Login

- **URL**: `/api/user/login/`
- **Method**: `POST`
- **Request Body**:
  ```json
  {
    "email": "user@example.com",
    "password": "yourpassword"
  }
  ```
- **Response**:
  - **200 OK**: Login successful with a JWT token.
  - **401 Unauthorized**: Invalid credentials.

### 3. Profile

- **URL**: `/api/user/profile/`
- **Method**: `GET`
- **Headers**: 
  ```http
  Authorization: Bearer <access_token>
  ```
- **Response**:
  - **200 OK**: Returns the user's id, name and email.

### 4. Change Password

- **URL**: `/api/user/change-password/`
- **Method**: `POST`
- **Request Body**:
  ```json
  {
    "old_password": "yourpassword@1",
    "password": "newpassword@1",
    "password2": "newpassword@1"
  }
  ```
- **Response**:
  - **200 OK**: Password changed successfully.
  - **400 Bad Request**: Validation errors.

### 5. Password Reset

- **URL**: `/api/user/rest-password/`
- **Method**: `POST`
- **Request Body**:
  ```json
  {
    "email": "user@example.com"
  }
  ```
- **Response**:
  - **200 OK**: A reset link is sent if the email is registered. The reply is the same either way.
  - **400 Bad Request**: Validation errors.

### 6. Confirm Password Reset

- **URL**: `/api/user/password-rest/{uid}/{token}/`
- **Method**: `POST`
- **Request Body**:
  ```json
  {
    "password": "newpassword@1",
    "password2": "newpassword@1"
  }
  ```
- **Response**:
  - **201 Created**: Password reset successfully.
  - **400 Bad Request**: Validation errors.

## Custom Renderers

Custom JSON renderers are used to format API responses for better consistency and readability.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

## Acknowledgements

This project uses the following third-party libraries:

- [Django](https://www.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [Simple JWT](https://django-rest-framework-simplejwt.readthedocs.io/)

## Contributing

Contributions are welcome! Please open an issue or submit a pull request.

## Contact
For any questions or issues, feel free to reach out.
---
Feel free to customize this README to better fit your project's specific details and requirements.
```
