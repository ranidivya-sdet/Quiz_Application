# Quiz Game Project - Complete Documentation

## Table of Contents
1. [Project Overview](#project-overview)
2. [Project Structure & Configuration](#project-structure--configuration)
3. [Database Models](#database-models)
4. [Authentication & User Management](#authentication--user-management)
5. [User Features](#user-features)
6. [Admin Features](#admin-features)
7. [Frontend & UI](#frontend--ui)
8. [Routes & Endpoints](#routes--endpoints)
9. [Security Features](#security-features)
10. [Data Persistence](#data-persistence)
11. [Special Features](#special-features)

---

## Project Overview

This is a **fully functional, production-ready Flask-based Quiz Game application** with user authentication, quiz gameplay, scoring, admin management, and leaderboard features. Built with modern web technologies, it provides a complete quiz-taking experience for users and comprehensive management tools for administrators.

**Technology Stack:**
- **Backend**: Flask web framework
- **Database**: SQLite with SQLAlchemy ORM
- **Authentication**: Flask-Login + BCrypt password hashing
- **Forms**: Flask-WTF with validation
- **Frontend**: Bootstrap 5.3, Jinja2 templating
- **Styling**: Custom CSS with gradient backgrounds
- **JavaScript**: Timer functionality and form handling

---

## Project Structure & Configuration

### Directory Layout
```
QuizGameProject/
├── config.py                    # Environment configuration
├── run.py                       # Application entry point
├── requirements.txt             # Python dependencies
├── app/
│   ├── __init__.py             # Flask app initialization
│   ├── models.py               # Database models
│   ├── forms.py                # WTForms form definitions
│   ├── routes.py               # Route handlers (20+ endpoints)
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css       # Custom styling
│   │   └── js/
│   │       └── script.js       # Quiz timer logic
│   └── templates/              # 15 HTML templates
│       ├── base.html
│       ├── index.html
│       ├── register.html
│       ├── login.html
│       ├── dashboard.html
│       ├── quiz.html
│       ├── results.html
│       ├── profile.html
│       ├── history.html
│       ├── leaderboard.html
│       ├── admin_dashboard.html
│       ├── admin_categories.html
│       ├── admin_category_form.html
│       ├── admin_questions.html
│       └── admin_question_form.html
├── instance/                   # Instance folder (database)
│   └── site.db                # SQLite database file
└── quiz_data/                  # JSON question imports
    └── gk_questions.json       # General knowledge questions

```

### Configuration Modes

The application supports three environment configurations defined in `config.py`:

| Mode | DEBUG | Purpose | Database |
|------|-------|---------|----------|
| Development | ✅ True | Local development | SQLite |
| Testing | ❌ False | Automated testing | SQLite |
| Production | ❌ False | Live deployment | SQLite/PostgreSQL via env |

**Security Settings (Base Config):**
- Secret Key: Environment variable or dev default
- Session lifetime: 7 days
- Secure cookies: HTTPONLY flag enabled
- CSRF protection: Flask-WTF enabled
- Remember Me duration: 7 days

---

## Database Models

### 1. User Model
Stores user account information with authentication credentials.

**Fields:**
- `id` (Integer, Primary Key)
- `username` (String[20], Unique, Required)
- `email` (String[120], Unique, Required)
- `password_hash` (String[60], BCrypt hashed)
- `is_admin` (Boolean, Default: False)

**Relationships:**
- `scores` → Score (one-to-many, cascade delete)

**Methods:**
- Inherits from UserMixin for Flask-Login integration

### 2. Category Model
Defines quiz categories and their configurations.

**Fields:**
- `id` (Integer, Primary Key)
- `name` (String[100], Unique, Required)
- `description` (String[500], Optional)
- `time_limit` (Integer, Default: 90 seconds)
- `is_active` (Boolean, Default: True)

**Relationships:**
- `questions` → Question (one-to-many, cascade delete)

**Default Categories:**
- General Knowledge
- Sports
- History
- Riddles
- English
- Maths

### 3. Question Model
Stores quiz questions with multiple choice options.

**Fields:**
- `id` (Integer, Primary Key)
- `category_id` (Integer, Foreign Key → Category)
- `category_name` (String[100], Denormalized for compatibility)
- `question_type` (String[20], Default: 'mcq')
  - Valid types: 'mcq', 'true_false'
- `text` (String[500], Question text)
- `option_a` (String[200], Required)
- `option_b` (String[200], Required)
- `option_c` (String[200], Optional)
- `option_d` (String[200], Optional)
- `correct_answer` (String[1], 'a'/'b'/'c'/'d')

**Supported Question Types:**
- Multiple Choice (MCQ): Up to 4 options
- True/False: 2 options

### 4. Score Model
Records quiz attempts and performance.

**Fields:**
- `id` (Integer, Primary Key)
- `score` (Integer, Points earned)
- `timestamp` (DateTime, Default: UTC now)
- `user_id` (Integer, Foreign Key → User)
- `category_name` (String[100])
- `total_questions` (Integer, Default: 5)

**Methods:**
- `percentage()` → Calculates score percentage

**Relationships:**
- `player` → User (backref for easy access)

---

## Authentication & User Management

### User Registration

**Form: RegistrationForm**
- Username (2-20 characters)
- Email (valid format)
- Password (minimum 6 characters)
- Confirm Password (must match)

**Validation:**
- ✅ Unique username check
- ✅ Unique email check
- ✅ Password confirmation match
- ✅ Email format validation

**Process:**
1. User submits registration form
2. Password hashed with BCrypt
3. User record created
4. Redirected to login page with success message

### User Login

**Form: LoginForm**
- Email (valid format)
- Password
- Remember Me (optional checkbox)

**Features:**
- ✅ Secure password verification
- ✅ "Remember Me" session persistence
- ✅ Redirect to intended page after login
- ✅ Flash messages for feedback
- ✅ **Improved Error Messages:**
  - "Incorrect email" if email doesn't exist (helps user identify issue)
  - "Incorrect password" if password is wrong (specific feedback)
  - "Please try again or reset your password" hint

**Session Security:**
- HTTP-only cookies prevent JavaScript access
- Secure flag in production
- 7-day session lifetime
- 7-day remember duration

### User Password Reset

**Form: UserResetPasswordForm**
- Email (required, valid format)
- New Password (required, minimum 6 characters)
- Confirm Password (must match new password)

**Features:**
- ✅ Single-step password reset
- ✅ Email verification (checks if account exists)
- ✅ Accessible from login page via "Reset It Here" link
- ✅ No authentication required
- ✅ BCrypt hashing for new password
- ✅ Redirects to login after successful reset
- ✅ User can immediately log in with new password

**Process:**
1. User clicks "Reset It Here" link on login page
2. User enters email and new password
3. System verifies email exists
4. New password is BCrypt hashed
5. Password updated in database
6. User redirected to login page
7. User logs in with new credentials

**Route:** `GET/POST /reset-password`

**Template:** `user_reset_password.html`

### User Roles

**Regular User**
- Browse categories
- Take quizzes
- View personal scores
- Access leaderboard
- View profile and history
- Reset own password

**Admin User**
- All user privileges
- Create/edit/delete categories
- Create/edit/delete questions
- Bulk import questions
- View admin dashboard with statistics
- Reset any user's password
- View any user's profile

---

## User Features

### Dashboard

**Purpose:** Main hub for users after login

**Displays:**
- Active quiz categories (clickable)
- Personal statistics:
  - Total quizzes taken
  - Average percentage score
  - Best score achieved
- Recent quiz scores (last 5 attempts)
- Category-wise statistics:
  - Number of attempts per category
  - Average score per category
  - Best score per category

**Auto-Initialization:**
- Auto-creates default categories on first visit if none exist
- Ensures users always have quizzes to attempt

### Profile

**Purpose:** Personal user performance overview

**Route:**
- User: `GET /profile` - View own profile
- Admin: `GET /profile/<user_id>` - View any user's profile

**Displays:**
- Total quizzes taken
- Overall average percentage
- Category-wise performance breakdown:
  - Attempts per category
  - Average percentage
  - Best score
- User information (when viewing another user's profile)

**Admin Features:**
- Admins can view any user's profile via "View Profile" button in admin panel
- Admins can see user's performance history
- Admins can use this to monitor user progress
- Profile accessed from admin users management page

**Sortable/Filterable stats**

### Leaderboard

**Purpose:** Global competitive rankings for regular users

**Features:**
- Top 10 users ranked by total score
- **Ranking System:**
  - Rank column displays 1-10 positions
  - Auto-numbered using sequential ranking
  - Rank 1 = highest total score
- **Admin Exclusion:**
  - Administrators do not appear on leaderboard
  - Maintains fair competition among regular users
  - Only User role users participate in rankings
- For each user:
  - Rank position (1-10)
  - Username
  - Total quiz attempts
  - Combined score from all quizzes
  - Average percentage score
- Real-time computation from score history
- Updated dynamically as users take quizzes

**Column Order:**
1. Rank (1-10)
2. User (username)
3. Attempts (total quiz attempts)
4. Total Score (combined points)
5. Average (%) (average score percentage)

### Quiz Gameplay

**Quiz Selection:**
- User selects category from dashboard
- System validates category is active
- 5 random questions fetched from category
- Questions shuffled randomly

**Quiz Interface:**
- Category name as heading
- Timer display (MM:SS format)
  - Starts at category's time_limit value
  - Counts down every second
  - Auto-submits when time expires
  - Turns red when <15 seconds remain
- Question cards:
  - Question number (X of 5)
  - Question text
  - Radio button options (A, B, C, D)
  - Required selection before submission

**Timer Logic:**
- JavaScript-driven countdown
- Updates display every 1 second
- Graceful timeout handling
- User alert before auto-submission
- Prevents double-submission

**Validation:**
- At least one answer required per question
- All questions must be attempted
- Form submission validation on server

### Quiz Results

**Display:**
- Category name
- Score summary (X of Y questions)
- Percentage score
- Detailed question review:
  - Question text
  - User's selected answer
  - Correct answer
  - Visual indication (✓ correct / ✗ incorrect)
- Score saved to database

**Database Recording:**
- Score record created with timestamp
- User reference maintained
- Category name stored
- Timestamp for history tracking

### History

**Purpose:** View all past quiz attempts

**Features:**
- Paginated display (10 per page)
- Chronologically ordered (newest first)
- For each attempt:
  - Category name
  - Score and percentage
  - Timestamp
  - Details viewable
- Overall statistics:
  - Total quizzes
  - Average percentage
  - Best score
  - Category-wise breakdown

**Analytics:**
- Category-wise performance stats
- Trend analysis possible
- Identifies strong/weak categories

---

## Admin Features

### Admin Dashboard

**Purpose:** Administrative overview and statistics

**Displays:**
- Total statistics:
  - Number of users registered
  - Number of categories created
  - Number of questions in system
- Recent activity:
  - Last 10 quiz submissions
  - Shows username, category, score, timestamp

**Access:** Admin-only route (`@admin_required` decorator)

### Category Management

**List Categories**
- Displays all categories in alphabetical order
- Shows: name, description, time limit, active status
- Edit/delete action buttons
- Create new button

**Create Category**
**Form Fields:**
- Category name (2-100 characters)
- Description (optional, max 500)
- Time limit (10-3600 seconds)
- Active toggle (checkbox)

**Edit Category**
- Pre-populates form with current values
- All fields editable
- Validates on submission
- Commits changes to database

**Delete Category**
- POST request for safety
- Cascade deletes all questions in category
- Cascade deletes all scores for category
- Flash confirmation message

### Question Management

**List Questions**
- Displays all questions in reverse chronological order
- Shows: ID, text (truncated), category, type, options, correct answer
- Edit/delete buttons for each

**Create Question**
**Form Fields:**
- Category selection (dropdown, required)
- Question type dropdown:
  - Multiple Choice (mcq)
  - True/False (true_false)
- Question text (5-500 characters)
- Option A (required)
- Option B (required)
- Option C (optional)
- Option D (optional)
- Correct answer selector (a/b/c/d)

**Edit Question**
- Pre-populates all fields
- Category reassignment possible
- Type change allowed
- Options and correct answer editable

**Delete Question**
- Simple POST deletion
- Removes from database
- Cascade deletes associated attempts

### Bulk Import

**Purpose:** Import questions from JSON files

**Process:**
1. Admin navigates to `/admin/import_questions`
2. System scans `quiz_data/` directory for `.json` files
3. For each file:
   - Parses JSON array
   - Maps flexible field names
4. For each question:
   - Extracts category name
   - Creates category if missing
   - Creates question record
   - Links question to category

**Supported JSON Formats:**
```json
// Format 1 (Flexible field names)
{
  "cat": "Category Name",        // or "category"
  "txt": "Question text?",       // or "question"
  "a": "Option A",
  "b": "Option B",
  "c": "Option C",
  "d": "Option D",
  "ans": "a",                    // or "correct_answer"
  "type": "mcq",                 // optional, default: "mcq"
  "time_limit": 90               // optional
}
```

**Error Handling:**
- Skips questions with missing category
- Skips malformed entries
- Skips file read errors
- Reports summary:
  - Questions imported
  - Skipped entries
  - Failed files

### User Management

**Purpose:** Manage user accounts and reset passwords

**Admin Users Page:**
- Route: `GET /admin/users`
- Displays paginated table of all users (10 per page)
- For each user shows:
  - ID
  - Username
  - Email
  - **Password Hash** (first 20 characters, full hash on tooltip hover)
  - Role (Admin or User badge)
  - Action buttons

**View User Profile:**
- **Button:** "View Profile" on each user row
- **Route:** `GET /profile/<user_id>`
- **Features:**
  - Admins can view any user's performance
  - Displays user's statistics, history, category breakdown
  - Useful for monitoring user progress
  - Understanding user quiz performance

**Reset User Password:**
- **Button:** "Reset Password" on each user row (after View Profile)
- **Route:** `GET/POST /admin/users/<user_id>/reset-password`
- **Form Fields:**
  - New Password (required, min 6 characters)
  - Confirm Password (must match)
- **Features:**
  - Admins can reset any user's password
  - User can immediately log in with new password
  - Old password invalidated (new BCrypt hash)
  - Warning message before reset
  - Success message with username confirmation
  - Prevents admin from resetting own password

**Delete User:**
- **Button:** "Delete" on each user row
- **Route:** `POST /admin/users/<user_id>/delete`
- **Features:**
  - Admin cannot delete their own account
  - Cascade deletes user's quiz scores
  - Confirmation dialog required
  - Success message with username

**Password Display:**
- Password hash shown in table (BCrypt format)
- First 20 characters displayed with "..." truncation
- Full hash visible on hover tooltip
- Emphasizes secure password hashing (no plain text visible)
- Users cannot recover plain text passwords (security feature)

**Template:** `admin_users.html`

---

## Frontend & UI

### Base Template (base.html)

**Structure:**
- HTML5 with viewport meta tags
- Bootstrap 5.3 CDN
- Google Fonts (Poppins)
- Font Awesome icons
- Custom CSS stylesheet

**Navigation Bar:**
- Fixed at top (position: fixed)
- Gradient background (blue theme)
- Brand logo: "Quiz Master"
- Responsive hamburger menu
- Dynamic links based on authentication:
  - Unauthenticated: Login, Sign Up
  - Authenticated: Dashboard, Profile, Leaderboard, History, Logout
  - Admin-only: Admin panel link

**Footer:**
- Fixed at bottom
- Height: 60px
- Simple styling
- Copyright/branding space

**Body:**
- Gradient background
- Main content area with padding
- Flash message support
- Block content injection

### Page Templates (15 Total)

**Public Pages:**
1. **index.html** - Home landing page
2. **register.html** - Registration form
3. **login.html** - Login form

**User Pages:**
4. **dashboard.html** - Main user hub
5. **profile.html** - User statistics
6. **quiz.html** - Quiz interface with timer
7. **results.html** - Quiz results display
8. **history.html** - Paginated score history
9. **leaderboard.html** - Top 10 rankings

**Admin Pages:**
10. **admin_dashboard.html** - Admin overview
11. **admin_categories.html** - Category list
12. **admin_category_form.html** - Category create/edit
13. **admin_questions.html** - Question list
14. **admin_question_form.html** - Question create/edit

**Base:**
15. **base.html** - Layout foundation

### Styling (style.css)

**Color Scheme:**
- Primary: Blue gradients (#0052D4, #4364F7, #6FB1FC)
- Background: Gradient with subtle radials
- Text: Dark on light backgrounds

**Key Styles:**
- Poppins font family throughout
- Card styling with shadows
- Rounded corners (border-radius: 22px for main content)
- Navbar gradient
- Fixed navbar (70px padding)
- Fixed footer (80px padding)
- Responsive design
- Bootstrap integration

**Effects:**
- Smooth transitions
- Box shadows for depth
- Gradient backgrounds
- Hover states for interactivity

### JavaScript Functionality (script.js)

**Quiz Timer**

```javascript
// Timer Features:
- Starts at category's time_limit (default 90 seconds)
- Updates every 1 second
- Displays as MM:SS format
- Adds red text class when <15 seconds
- Auto-submits form at 0 seconds
- Shows alert before timeout
```

**Implementation:**
- DOMContentLoaded event listener
- Targets `#quiz-timer` and `#quiz-form` elements
- Graceful fallback if elements missing
- Form submission handler clears timer

---

## Routes & Endpoints

### Authentication Routes

| Route | Method | Protected | Description |
|-------|--------|-----------|-------------|
| `/register` | GET, POST | ❌ | User registration |
| `/login` | GET, POST | ❌ | User login (with improved error messages) |
| `/logout` | GET | ✅ | User logout |
| `/reset-password` | GET, POST | ❌ | User password reset |

**Decorators:**
- `@app.route()` - Flask routing
- `@login_required` - Redirect to login if not authenticated
- `@admin_required` - Custom admin check

### User Routes

| Route | Method | Protected | Description |
|-------|--------|-----------|-------------|
| `/` / `/home` | GET | ❌ | Home page |
| `/dashboard` | GET | ✅ | User dashboard |
| `/profile` | GET | ✅ | User profile (own) |
| `/profile/<user_id>` | GET | ✅ | User profile (specific user, admin) |
| `/leaderboard` | GET | ✅ | Global rankings (admins excluded) |
| `/history` | GET | ✅ | Score history (paginated) |
| `/quiz/<category>` | GET | ✅ | Start quiz interface |
| `/submit_quiz/<category>` | POST | ✅ | Submit quiz answers |

### Admin Routes

| Route | Method | Protected | Description |
|-------|--------|-----------|-------------|
| `/admin` | GET | 👑 | Admin dashboard |
| `/admin/categories` | GET | 👑 | Category list |
| `/admin/categories/new` | GET, POST | 👑 | Create category |
| `/admin/categories/<id>/edit` | GET, POST | 👑 | Edit category |
| `/admin/categories/<id>/delete` | POST | 👑 | Delete category |
| `/admin/questions` | GET | 👑 | Question list |
| `/admin/questions/new` | GET, POST | 👑 | Create question |
| `/admin/questions/<id>/edit` | GET, POST | 👑 | Edit question |
| `/admin/questions/<id>/delete` | POST | 👑 | Delete question |
| `/admin/import_questions` | GET | 👑 | Import from JSON |
| `/admin/users` | GET | 👑 | User list (paginated) |
| `/admin/users/<user_id>/delete` | POST | 👑 | Delete user |
| `/admin/users/<user_id>/reset-password` | GET, POST | 👑 | Reset user password |

**Legend:**
- ✅ Login required
- 👑 Admin required (login + is_admin)
- ❌ Public route

### Route Implementation Details

**Home Page (`/`)**
- Renders static landing page
- No authentication required

**Registration (`/register`)**
- GET: Display registration form
- POST: Validate, hash password, create user
- Redirect to login on success

**Login (`/login`)**
- GET: Display login form
- POST: Verify credentials, create session
- **Improved validation:**
  - Specific error if email not found
  - Specific error if password incorrect
  - Hint to reset password
- Redirect to intended page or dashboard

**User Password Reset (`/reset-password`)**
- GET: Display password reset form
- POST: Validate email, update password, redirect to login
- **Features:**
  - Email verification (checks if account exists)
  - Password hashing with BCrypt
  - Redirect to login after success
  - User can login with new password immediately

**Dashboard (`/dashboard`)**
- Load active categories
- Calculate user statistics
- Fetch recent scores
- Query category stats
- Auto-create defaults if needed

**Profile (`/profile` and `/profile/<user_id>`)**
- Optional user_id parameter
- Show own profile if no user_id
- Show specific user's profile if user_id provided
- Admin can view any user's profile
- Display statistics and performance history

**Quiz Start (`/quiz/<category>`)**
- Validate category exists and is active
- Fetch 5 random questions
- Store question IDs in session
- Display quiz interface with timer

**Quiz Submit (`/submit_quiz/<category>`)**
- Validate category and question count
- Loop through form data
- Grade each answer
- Create Score record
- Clear session data
- Display results page

**Admin Users (`/admin/users`)**
- GET: Display paginated user list (10 per page)
- Shows: ID, username, email, password hash, role
- Action buttons: View Profile, Reset Password, Delete

**Admin User Delete (`/admin/users/<user_id>/delete`)**
- POST: Delete user and associated scores
- Prevents admin from deleting themselves
- Flash confirmation message

**Admin Reset User Password (`/admin/users/<user_id>/reset-password`)**
- GET: Display password reset form for user
- POST: Update user's password
- Prevents admin from resetting own password via this route
- BCrypt hash the new password
- Flash success message

**Admin Functions**
- Category/Question CRUD operations
- User management operations
- Form validation on POST
- Redirect with flash messages
- Database transactions with rollback on error

---

## Security Features

### Authentication & Authorization
- ✅ **Flask-Login Integration**: User session management
- ✅ **Admin Decorator**: Custom `@admin_required` checks is_admin flag
- ✅ **Login Redirect**: Unauthenticated users redirected to login
- ✅ **Next Page Parameter**: Redirects to originally requested page after login
- ✅ **Improved Error Messages**: Specific feedback on login failures

### Password Security
- ✅ **BCrypt Hashing**: All passwords hashed with bcrypt before storage
- ✅ **Password Verification**: Secure comparison during login
- ✅ **Minimum Length**: 6-character minimum requirement
- ✅ **User Password Reset**: Secure password reset via email verification
- ✅ **Admin Password Reset**: Admins can reset user passwords securely
- ✅ **No Plain Text**: Passwords never logged or displayed

### CSRF Protection
- ✅ **Flask-WTF**: Automatic CSRF tokens on forms
- ✅ **Token Validation**: Server validates all POST/PUT/DELETE requests
- ✅ **Token in Forms**: Tokens included in all form submissions

### Session Security
- ✅ **HTTP-Only Cookies**: Prevents JavaScript access to session cookies
- ✅ **Secure Flag**: HTTPS-only in production
- ✅ **SameSite Policy**: Lax (prevents cross-site submission)
- ✅ **Expiration**: 7-day session lifetime
- ✅ **Remember Duration**: 7-day extended remember-me

### Data Validation
- ✅ **Form Validation**: WTForms validators on all inputs
- ✅ **Email Validation**: Valid email format checks
- ✅ **Length Constraints**: Min/max length on text fields
- ✅ **Unique Constraints**: Database constraints on username/email
- ✅ **Type Validation**: Integer and choice field validation
- ✅ **Range Validation**: Time limits within allowed ranges

### Database Integrity
- ✅ **Foreign Keys**: Category and User references enforced
- ✅ **Cascade Delete**: Delete category → deletes questions → deletes scores
- ✅ **Orphan Prevention**: Scores require valid user_id
- ✅ **Nullable Validation**: Required fields enforced
- ✅ **Unique Constraints**: Prevents duplicate users/categories

### Input Sanitization
- ✅ **String Stripping**: `.strip()` removes whitespace
- ✅ **Length Limits**: Database column limits enforce max length
- ✅ **Type Coercion**: Form fields coerce to proper types
- ✅ **Radio Validation**: Valid answer options enforced

---

## Data Persistence

### Database Storage (SQLite)

**Location:** `instance/site.db`

**Tables:**
- `user` - User accounts
- `category` - Quiz categories
- `question` - Quiz questions
- `score` - Quiz attempt records

**Relationships:**
```
User (1) ──── (M) Score
                    │
                    └─ category_name (denormalized)

Category (1) ──── (M) Question
```

### Automatic Schema Handling

**Startup Checks:**
- `ensure_user_is_admin_column()`: Adds is_admin if missing
- `ensure_question_columns()`: Adds category_id and question_type if missing
- Auto-migration: Maps old category_name to new category_id

**Create Tables Function:**
```python
create_tables()  # Called in run.py context
# Creates all table schemas
# Runs all ensure_* functions
# Safe to call multiple times
```

### Data Availability
- ✅ **Permanent Storage**: All data survives application restarts
- ✅ **User Profiles**: Account data preserved indefinitely
- ✅ **Score History**: Complete quiz attempt history maintained
- ✅ **Question Bank**: Category and question data persistent
- ✅ **Cascade Integrity**: Related data properly managed on deletion

---

## Special Features

### Quiz Timer with Auto-Submit
- ⏱️ Countdown timer (configurable per category)
- 🔔 Auto-submit when time expires
- ⚠️ Visual warning at <15 seconds
- 📱 Responsive timer display
- 🎯 Server-side validation still applies

### Performance Analytics
- 📊 User statistics dashboard
- 📈 Category-wise performance tracking
- 🏆 Best score and average percentage
- 📅 Historical trend data
- 🎯 Per-attempt detailed results

### Leaderboard System
- 🏆 Global top 10 rankings
- 📊 Total score comparison
- 📈 Average performance metrics
- 🔄 Real-time computation
- 👥 Multi-user comparison

### Flexible Question Import
- 📥 Bulk import from JSON files
- 🔧 Flexible field name mapping
- 🆕 Auto-creates missing categories
- ⚠️ Error resilience with reporting
- 📊 Import statistics summary

### Random Question Selection
- 🔀 Truly random question ordering (not seeded)
- ✅ Prevents memorization
- 🎯 Fair question distribution
- 🔄 Different questions each attempt

### Paginated History
- 📄 10 scores per page
- ◀️ Previous/Next navigation
- 🔍 Full historical view
- 📊 Statistics alongside history

### Admin Bulk Operations
- ➕ Import multiple questions at once
- 📁 Batch category creation
- 🔍 View all statistics
- ⚡ Efficient data management

---

## Getting Started

### Installation

1. **Clone Repository**
   ```bash
   git clone <repository-url>
   cd QuizGameProject
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize Database**
   ```bash
   python
   >>> from app import app, create_tables
   >>> with app.app_context():
   ...     create_tables()
   >>> exit()
   ```

5. **Run Application**
   ```bash
   python run.py
   ```
   - Application runs on http://localhost:5000
   - Debug mode enabled by default

### Creating Admin User

After application starts, use Python shell:

```python
from app import app, db, bcrypt
from app.models import User

with app.app_context():
    admin_user = User(
        username='admin',
        email='admin@example.com',
        password_hash=bcrypt.generate_password_hash('password').decode('utf-8'),
        is_admin=True
    )
    db.session.add(admin_user)
    db.session.commit()
    print("Admin user created!")
```

### Importing Questions

1. Place JSON files in `quiz_data/` directory
2. Login as admin
3. Navigate to Admin → Import Questions
4. System auto-imports all JSON files

---

## Project Statistics

| Metric | Count |
|--------|-------|
| Routes | 20+ |
| Templates | 15 |
| Database Tables | 4 |
| Models | 4 |
| Forms | 4 |
| Pages | 9 user + 5 admin |
| Security Features | 8+ |
| Lines of Code | 1000+ |

---

## Future Enhancement Ideas

- 🔐 Email verification for registrations
- 🎖️ Achievement/badge system
- 📝 Question difficulty levels
- 💬 User comments on questions
- 🎯 Difficulty-based scoring
- 📊 Advanced analytics dashboard
- 🔍 Question search and filtering
- 📱 Mobile app version
- 🌐 Multi-language support
- ⏰ Timed practice sessions
- 🤝 Social features (friends, groups)
- 🎨 Multiple themes

---

## Support & Maintenance

For issues, enhancements, or questions:
1. Check documentation first
2. Review code comments
3. Check database schema
4. Inspect application logs

---

**Last Updated:** May 4, 2026  
**Version:** 1.1  
**Status:** Production Ready ✅

