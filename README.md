# TDD Kata: Event Ticket Booking System

A full-stack Event Ticket Booking System developed as part of the Incubyte Software Craftsperson Apprenticeship assessment.

The application allows customers to register, log in, browse upcoming events, book tickets, view booking history, and cancel bookings. Administrators can manage events.

## Technologies Used

### Backend
- Python
- FastAPI
- SQLAlchemy
- SQLite
- Pytest
- JWT Authentication

### Frontend
- React.js
- Vite
- Axios
- React Router

## Features

### Authentication
- User registration
- User login
- Password hashing
- JWT-based authentication
- Role-based access for administrators

### Event Management
- Create events (Admin)
- Update events (Admin)
- Delete events (Admin)
- View upcoming events
- Search events
- Filter events by category
- Prevent booking for past events

### Ticket Booking
- Book one or more tickets
- Validate ticket availability
- Automatically update available seats
- Calculate total booking price
- Store booking details and booking-time price

### Booking Management
- View personal booking history
- Cancel bookings
- Restore available seats after cancellation
- Prevent duplicate cancellations
- Allow cancellation only by the booking owner and before the event starts

## Project Structure

```text
incubyte-event-ticket-booking/
│
├── backend/
│   ├── app/
│   │   ├── routers/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── tests/
│   │   ├── database.py
│   │   └── main.py
│   ├── create_admin.py
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vite.config.js
│
├── .gitignore
└── README.md
```

## Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/Leelamohan-Kondiboina/incubyte-event-ticket-booking.git
cd incubyte-event-ticket-booking
```

### 2. Backend Setup

Create and activate a Python virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r backend/requirements.txt
```

Set the JWT secret key:

```powershell
$env:SECRET_KEY = "your-own-random-secret-key-at-least-32-characters-long"
```

### 3. Start the Backend

From the project root:

```powershell
python -m uvicorn app.main:app --reload --app-dir backend
```

Backend URL:

http://127.0.0.1:8000/

API documentation:

http://127.0.0.1:8000/docs

### 4. Frontend Setup

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Frontend URL:

http://localhost:5173/

### 5. Create an Admin Account

Set the admin credentials using environment variables in the backend terminal:

```powershell
$env:ADMIN_EMAIL = "your-admin-email"
$env:ADMIN_PASSWORD = "your-strong-admin-password"
```

From the backend directory, execute:

```powershell
python create_admin.py
```

Do not commit actual passwords or secret keys to GitHub.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register` | Register a customer |
| POST | `/api/auth/login` | User login |
| POST | `/api/events/` | Create an event (Admin) |
| GET | `/api/events/` | List and search upcoming events |
| PUT | `/api/events/{event_id}` | Update an event (Admin) |
| DELETE | `/api/events/{event_id}` | Delete an event (Admin) |
| POST | `/api/bookings/` | Book tickets |
| GET | `/api/bookings/me` | View personal bookings |
| DELETE | `/api/bookings/{booking_id}` | Cancel a booking |

Protected endpoints require a valid JWT bearer token.

## Test-Driven Development

The backend was developed using the TDD approach:

1. Red – Write a test that initially fails.
2. Green – Implement the minimum code required to pass the test.
3. Refactor – Improve the implementation while keeping tests passing.

Backend tests are written using Pytest.

Run the test suite:

```powershell
python -m pytest backend/app/tests/ -v
```

**Latest verified test result: 30 passed.**

## Database

SQLite is used for persistent data storage.

The database stores:
- User details
- Event details
- Booking details
- Ticket counts
- Booking-time prices
- Booking status

## My AI Usage

### AI Tool Used
- ChatGPT (OpenAI)

### How I Used ChatGPT

I used ChatGPT as an AI assistant throughout the development of this Event Ticket Booking System.

My usage included:

- Understanding the assessment requirements and breaking the project into smaller development tasks.
- Discussing backend architecture, API design, and database structure.
- Understanding and applying Test-Driven Development (TDD), including the Red-Green-Refactor cycle.
- Getting assistance with Python, FastAPI, SQLAlchemy, React.js, and Pytest implementation.
- Understanding JWT authentication and authorization.
- Working through booking validation, seat availability, cancellation, and database operations.
- Troubleshooting development errors and improving project documentation.

### My Reflection

ChatGPT helped me understand technical concepts, troubleshoot errors, and approach development tasks more efficiently.

I learned the importance of reviewing AI-generated suggestions instead of accepting them without verification. I used tests and application behaviour to check the implementation.

I take responsibility for understanding the project, its implementation, and the technical decisions involved. I am prepared to explain the code, test cases, and overall architecture during the technical discussion.

## Screenshots

Application screenshots will be maintained in the `screenshots/` directory.

## Future Improvements

- Dedicated admin dashboard in the frontend
- Automated email booking confirmations
- Integration with online payment gateways
- Deployment to a cloud platform

## Author

Developed as part of the Incubyte Software Craftsperson Apprenticeship assessment.

**Leelamohan Kondiboina**

M.Tech Student | Computer Science and Engineering