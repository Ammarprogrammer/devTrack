# DevTrack API

A modern, secure task management API built with FastAPI and SQLModel. DevTrack allows teams to organize projects, assign tasks, track progress, and collaborate through comments.

## 🚀 Features

- **User Authentication**: Secure registration and login with JWT tokens
- **Project Management**: Create and manage personal projects
- **Task Tracking**: Assign tasks with priorities (low/medium/high) and statuses (todo/in_progress/done)
- **Team Collaboration**: Assign tasks to team members and add comments
- **Role-Based Permissions**: Project owners control their projects, assignees manage their tasks
- **Automatic API Documentation**: Interactive Swagger UI at `/docs`
- **PostgreSQL Database**: Robust data storage with SQLModel ORM
- **Security**: Argon2 password hashing and JWT authentication

## 🛠 Tech Stack

- **Backend**: FastAPI (Python web framework)
- **Database**: PostgreSQL with SQLModel ORM
- **Authentication**: JWT tokens with python-jose
- **Password Hashing**: Argon2 via passlib
- **Validation**: Pydantic models
- **Testing**: pytest with FastAPI TestClient
- **Deployment**: Uvicorn ASGI server

## 📋 Prerequisites

- Python 3.11 or higher
- PostgreSQL database
- pip (Python package manager)

## 🔧 Installation

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd revision
   ```

2. **Create a virtual environment**

   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**

   Create a `.env` file in the root directory:

   ```env
   DATABASE_URL=postgresql://username:password@localhost:5432/devtrack_db
   SECRET_KEY=your-super-secret-key-here-change-this-in-production
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=30
   ```

5. **Set up the database**

   Make sure PostgreSQL is running and create a database for the project.

6. **Run the application**
   ```bash
   uvicorn app.main:app --reload
   ```

The API will be available at `http://localhost:8000`

## 📖 Usage

### API Documentation

Once the server is running, visit `http://localhost:8000/docs` for interactive API documentation powered by Swagger UI.

### Authentication Flow

1. **Register a new user**

   ```bash
   POST /auth/register
   {
     "name": "John Doe",
     "email": "john@example.com",
     "password": "securepassword"
   }
   ```

2. **Login to get JWT token**

   ```bash
   POST /auth/login
   {
     "username": "john@example.com",
     "password": "securepassword"
   }
   ```

3. **Use the token in subsequent requests**
   Add `Authorization: Bearer <your-token>` header to authenticated endpoints.

### Key Endpoints

- `POST /auth/register` - Register new user
- `POST /auth/login` - Login and get token
- `GET /auth/users/me` - Get current user info
- `POST /projects/` - Create a new project
- `GET /projects/` - List user's projects
- `POST /projects/{project_id}/tasks/` - Create task in project
- `GET /projects/{project_id}/tasks/` - List tasks in project
- `PUT /tasks/{task_id}` - Update task (owner or assignee only)
- `POST /tasks/{task_id}/comments/` - Add comment to task

## 🏗 Project Structure

```
app/
├── main.py              # FastAPI application entry point
├── config.py            # Application settings and configuration
├── database.py          # Database connection and session management
├── models/              # SQLModel database models
│   ├── user.py
│   ├── project.py
│   ├── task.py
│   └── comment.py
├── routers/             # API route handlers
│   ├── auth.py
│   ├── projects.py
│   └── tasks.py
└── schemas/             # Pydantic request/response models
    ├── auth.py
    ├── user.py
    ├── projects.py
    ├── task.py
    └── comment.py
core/
├── security.py          # Password hashing and JWT utilities
└── dependencies.py      # Authentication dependencies
tests/
└── test_api.py          # API endpoint tests using FastAPI TestClient
```

## 🔐 Security Features

- **Password Security**: Argon2 hashing for secure password storage
- **JWT Authentication**: Stateless token-based authentication
- **Permission System**: Granular access control (project owners vs assignees)
- **Input Validation**: Pydantic models ensure data integrity
- **SQL Injection Protection**: SQLModel ORM prevents SQL injection

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙋 Support

If you have any questions or need help, please open an issue on GitHub.

## 🚀 Deployment

For production deployment:

1. Set `ACCESS_TOKEN_EXPIRE_MINUTES` to a reasonable value (e.g., 1440 for 24 hours)
2. Use a strong, random `SECRET_KEY`
3. Configure PostgreSQL with proper security settings
4. Use HTTPS in production
5. Consider using a reverse proxy like Nginx

## 🧪 Testing

The project includes comprehensive API tests using FastAPI's TestClient and pytest.

### Running Tests

```bash
# Using uv (recommended)
uv run pytest -v

# Or using pytest directly
pytest -v

# For more detailed output
pytest -v -s
```

### Test Coverage

The test suite includes 5 key API tests:

1. **User Registration**: Tests user registration endpoint and password security
2. **User Login**: Tests authentication and JWT token generation
3. **Project Creation**: Tests authenticated project creation
4. **Task Creation**: Tests task creation within projects
5. **User Profile**: Tests retrieving current user information

### Test Features

- **Database Isolation**: Each test creates fresh database tables and cleans up afterward
- **Authentication Testing**: Tests JWT token-based authentication flow
- **API Validation**: Verifies request/response schemas and status codes
- **Security Checks**: Ensures passwords are never returned in responses

Run tests regularly to ensure API functionality remains intact during development.

## 📊 Database Schema

The application uses the following main entities:

- **Users**: Authentication and profile information
- **Projects**: Containers for tasks, owned by users
- **Tasks**: Work items with assignees, priorities, and statuses
- **Comments**: Discussion threads on tasks

All relationships use foreign keys with appropriate cascade deletes.
