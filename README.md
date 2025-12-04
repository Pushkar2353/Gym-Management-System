# 🏋️ Gym Management System

A comprehensive gym management system built with Python, Streamlit, and MySQL.

## Features

- **Member Management**: Registration, profiles, progress tracking
- **Workout Logging**: Exercise tracking with automatic calorie calculation
- **Progress Tracking**: Performance scoring, streaks, personal bests
- **Session Scheduling**: Trainer sessions with conflict detection
- **Booking Management**: Session booking with capacity management
- **Trainer Management**: Trainer profiles, client assignments
- **Workout Plans**: Plan creation and assignment
- **Payment Processing**: Payment recording and history
- **Reports & Analytics**: Comprehensive reporting for admins
- **Automated Features**: Triggers for progress calculation, conflict detection

## User Roles

### Customer
- View profile and progress
- Log workouts
- Book training sessions
- View workout plans
- Track payments

### Trainer
- View assigned clients
- Manage schedule
- Create workout plans
- Track client progress

### Admin
- Manage members and trainers
- Create and manage sessions
- Resolve conflicts
- Generate reports
- Process payments

## Tech Stack

- **Backend**: Python 3.9+
- **Frontend**: Streamlit
- **Database**: MySQL 8.0+
- **Libraries**: 
  - mysql-connector-python
  - python-dotenv
  - pandas
  - bcrypt

## Installation

### Prerequisites
- Python 3.9 or higher
- MySQL 8.0 or higher

### Setup Steps

1. **Clone or download the repository**
```bash
   cd gym_management_system
```

2. **Create virtual environment**
```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
   pip install -r requirements.txt
```

4. **Setup MySQL database**
   
   Run the SQL files in order:
```bash
   mysql -u root -p < database/1_schema_creation.sql
   mysql -u root -p gym_management < database/2_views.sql
   mysql -u root -p gym_management < database/3_triggers.sql
   mysql -u root -p gym_management < database/4_stored_procedures.sql
   mysql -u root -p gym_management < database/5_sample_data.sql
```

5. **Configure environment**
   
   Copy `.env.example` to `.env` and update with your MySQL credentials:
```
   cp .env.example .env
```
   
   Edit `.env` and set your MySQL password:
```
   DB_PASSWORD=your_mysql_password
```

6. **Run the application**
```bash
   streamlit run app.py
```

7. **Access the application**
   
   Open your browser to: http://localhost:8501

## Demo Credentials

### Customer
- Email: `member1@email.com`
- Password: `Member123!`

### Trainer
- Email: `trainer1@gym.com`
- Password: `Trainer123!`

### Admin
- Email: `admin@gym.com`
- Password: `Admin123!`

## Project Structure
```
gym_management_system/
├── database/               # SQL files
├── core/                   # Core modules
│   ├── config.py
│   ├── database.py
│   ├── base.py
│   ├── auth.py
│   └── utils.py
├── features/               # Business logic modules
│   ├── member/
│   ├── workout_log/
│   ├── progress/
│   ├── exercise/
│   ├── session/
│   ├── booking/
│   ├── trainer/
│   ├── workout_plan/
│   ├── payment/
│   ├── conflict/
│   ├── notification/
│   └── reports/
├── pages/                  # Frontend pages
│   ├── login_page.py
│   ├── registration_page.py
│   ├── customer_dashboard.py
│   ├── trainer_dashboard.py
│   └── admin_dashboard.py
├── .env                    # Configuration (create from .env.example)
├── requirements.txt
├── app.py                  # Main application
└── README.md
```

## Database Schema

The system uses 15+ tables including:
- Users and Roles
- Members and Trainers
- Exercises and Workout Logs
- Sessions and Bookings
- Workout Plans
- Payments
- Notifications
- Session Conflicts

## Automated Features

- **Progress Calculation**: Automatically updated after each workout
- **Conflict Detection**: Automatic detection of session conflicts
- **Capacity Management**: Automatic booking count updates
- **Notifications**: Automated alerts for bookings and events
- **Performance Scoring**: Calculated based on workout frequency and consistency

## Development

To contribute or modify:

1. Follow the existing code structure
2. Use stored procedures for complex database operations
3. Add validation in validators.py files
4. Keep UI components reusable
5. Test with the demo data provided

## License

This project is for educational purposes.

## Support

For issues or questions, please check the code comments or database stored procedures.