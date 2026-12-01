# Spec: Login and Logout

## Overview
Make the existing `/login` page functional and replace the `/logout` placeholder. Today `GET /login` only renders the form, its `POST` has no handler, and `/logout` returns a placeholder string. This step adds session-based authentication: look up the user by email, verify the password against the stored werkzeug hash, store the user's id and name in Flask's signed `session` cookie, and clear it on logout. The navbar changes to reflect whether someone is signed in. Login builds on the accounts created in Step 2 (Registration) and is the gate that Step 4 (Profile) and the expense CRUD steps (7–9) rely on to know who the current user is.

## Depends on
- **Step 1 — Database setup**: `get_db()` and the `users` table (`id`, `name`, `email` UNIQUE, `password_hash`) in `database/db.py`, plus the seeded demo user (`demo@spendly.com` / `demo123`).
- **Step 2 — Registration**: `create_user()`, `app.secret_key` (needed for the session), and the flash-message rendering already in `templates/login.html`.

## Routes
- `GET /login` — render the sign-in form. If already signed in, redirect to `/profile` — public
- `POST /login` — normalise the email, look up the user, verify the password with `check_password_hash`. On success, clear the session, set `session["user_id"]` and `session["user_name"]`, flash "Welcome back, <name>." and redirect to `/profile`. On failure, re-render `login.html` with a generic error and the entered email, status `401` — public
- `GET /logout` — clear the session, flash "You've been signed out.", redirect to `/login`. Safe to call when not signed in — public
- `GET /register` — (existing) additionally redirect to `/profile` if already signed in — public

`/profile` stays a placeholder (Step 4). It is the post-login landing target only.

## Database changes
No database changes. The `users` table already has every column needed.

Add one helper to `database/db.py` so that `app.py` contains no SQL:
- `get_user_by_email(email)` — returns the matching `users` row (`sqlite3.Row`) or `None`, using a parameterised query and `try/finally` to close the connection.

## Templates
- **Create:** none
- **Modify:**
  - `templates/login.html` — keep the entered email in the input after an error (`value="{{ email or '' }}"`). Never echo the password. Existing flash and `{% if error %}` blocks stay as is.
  - `templates/base.html` — make the navbar session-aware: when `session.user_id` is set, show the user's name (linking to `/profile`) and a "Sign out" link to `/logout` instead of "Sign in" / "Get started".

## Files to change
- `app.py` — import `session` and `check_password_hash`; implement `POST /login`; replace the `/logout` placeholder; add the signed-in redirect to `GET /login` and `GET /register`.
- `database/db.py` — add `get_user_by_email()`.
- `templates/login.html` — keep the entered email on error.
- `templates/base.html` — session-aware navbar links.
- `static/css/style.css` — only if the navbar's signed-in state needs a style (e.g. `.nav-user`), built from existing CSS variables.

## Files to create
- `.claude/specs/03-login-and-logout.md` (this spec)

## New dependencies
No new dependencies. `werkzeug` ships with Flask, and Flask's built-in `session` is used (no Flask-Login).

## Rules for implementation
- No SQLAlchemy or ORMs. Use raw `sqlite3` through `get_db()`.
- Parameterised queries only. Never build SQL with string formatting or f-strings.
- Passwords hashed with werkzeug. Verify with `werkzeug.security.check_password_hash`. Never compare plaintext, and never store or log passwords.
- Use CSS variables. Never hardcode hex values.
- All templates extend `base.html`.
- Normalise the email with `.strip().lower()`, the same as registration. Do not strip the password.
- Do **not** enforce the 8-character minimum at login: the seeded demo password `demo123` is 7 characters and must still work.
- Use one generic error for an unknown email and a wrong password ("Invalid email or password."), so the form does not reveal which accounts exist.
- Call `session.clear()` before setting the user's keys on login (prevents session fixation) and on logout.
- Store only `user_id` and `user_name` in the session. Never store the password hash.
- Always close the DB connection with `try/finally`, as earlier steps do.
- Keep `/logout` as `GET` for now (the navbar uses a plain link).
- Do not build the profile page or a `login_required` decorator. Those belong to Step 4 and later.
- Keep the other placeholder routes (`/profile`, `/expenses/...`) untouched.

## Definition of done
- [ ] `python app.py` starts without errors, and `GET /login` renders the form as before.
- [ ] Signing in as `demo@spendly.com` / `demo123` redirects to `/profile` (placeholder text), and the navbar shows "Demo User" and "Sign out".
- [ ] Signing in with a case or whitespace variant (`  Demo@Spendly.com `) also works.
- [ ] A user created through `/register` can sign in with the password they chose.
- [ ] A wrong password shows "Invalid email or password.", keeps the entered email, and leaves the password field empty.
- [ ] An unregistered email shows the same "Invalid email or password." message.
- [ ] While signed in, visiting `/login` or `/register` redirects to `/profile`.
- [ ] Clicking "Sign out" redirects to `/login` with "You've been signed out.", and the navbar shows "Sign in" / "Get started" again.
- [ ] Visiting `/logout` while not signed in redirects to `/login` without an error.
- [ ] The session cookie does not contain the password or the hash. Decode it with `flask.sessions` or inspect `session` in a test.
- [ ] Registration still works end to end, and the "Account created — please sign in" flash still appears on `/login`.
- [ ] The landing, terms and privacy pages still render, with no hardcoded colours added.
