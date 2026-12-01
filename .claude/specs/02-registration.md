# Spec: Registration

## Overview
Make the existing `/register` page functional. Today `GET /register` only renders the form, and the form's `POST` has no handler. This step adds server-side handling: validate the submitted name, email and password, reject duplicate emails, hash the password with werkzeug, insert the new row into the `users` table, and redirect to the sign-in page with a success message. Registration is the first piece of authentication on the Spendly roadmap. Login/logout (Step 3) and the profile page (Step 4) build on the accounts created here. This step does **not** log the user in or create a session; that belongs to Step 3.

## Depends on
- **Step 1 — Database setup**: `get_db()`, `init_db()` and the `users` table (`id`, `name`, `email` UNIQUE, `password_hash`, `created_at`) in `database/db.py`.

## Routes
- `GET /register` — render the registration form (already exists, unchanged behaviour) — public
- `POST /register` — validate input, create the user, then redirect to `/login` with a success flash. On error, re-render `register.html` with an `error` message and the previously entered name/email — public

## Database changes
No database changes. The `users` table from Step 1 already has every column needed, plus the `UNIQUE` constraint on `email`.

Add one helper to `database/db.py` so that `app.py` contains no SQL:
- `create_user(name, email, password)` — hashes the password with `generate_password_hash`, inserts the row with a parameterised query, and returns the new user id. Raises `sqlite3.IntegrityError` on a duplicate email; the route catches it.

## Templates
- **Create:** none
- **Modify:**
  - `templates/register.html` — keep the entered `name` and `email` in the inputs when an error re-renders the form (`value="{{ name or '' }}"`). Add `minlength="8"` to the password input. The existing `{% if error %}` block stays as is.
  - `templates/login.html` — show flashed messages (`get_flashed_messages(with_categories=true)`) above the form, so "Account created — please sign in" appears after registration.

## Files to change
- `app.py` — register the route for `GET` and `POST`; import `request`, `redirect`, `url_for`, `flash`; set `app.secret_key` (read from the `SECRET_KEY` env var, with a dev fallback) so flash works; add validation and error handling.
- `database/db.py` — add `create_user()`.
- `templates/register.html` — keep entered values; add `minlength`.
- `templates/login.html` — render flashed messages.
- `static/css/style.css` — add an `.auth-success` style next to `.auth-error`, built from the existing CSS variables (only if no suitable class exists).

## Files to create
- `.claude/specs/02-registration.md` (this spec)

## New dependencies
No new dependencies. `werkzeug` already ships with Flask.

## Rules for implementation
- No SQLAlchemy or ORMs. Use raw `sqlite3` through `get_db()`.
- Parameterised queries only. Never build SQL with string formatting or f-strings.
- Hash passwords with `werkzeug.security.generate_password_hash`. Never store or log plaintext passwords.
- Use CSS variables. Never hardcode hex values.
- All templates extend `base.html`.
- Validation rules, applied server-side (never trust client-side `required`/`minlength` alone):
  - `name`: required after `.strip()`, at most 100 characters.
  - `email`: required after `.strip()`, normalised to lowercase, must contain `@` and a `.` in the domain part.
  - `password`: required, at least 8 characters, not stripped.
- Report a duplicate email with a friendly message ("An account with that email already exists"). Detect it by catching `sqlite3.IntegrityError`, not by a separate pre-check alone (avoids a race).
- Always close the DB connection, using `try/finally` as Step 1 does.
- Never echo the password back into the form on error.
- Do not create a session or log the user in. That is Step 3.
- Keep the existing placeholder routes untouched.

## Definition of done
- [ ] `python app.py` starts without errors and `GET /register` renders the form as before.
- [ ] Submitting a valid name, email and password (8+ chars) redirects to `/login`, and "Account created — please sign in" shows there.
- [ ] The new user appears in the `users` table with a werkzeug hash (starts with `scrypt:` or `pbkdf2:`), not the plaintext password.
- [ ] Registering with `Demo@Spendly.com` (case variant of the seeded user) shows "An account with that email already exists", and no row is inserted.
- [ ] Submitting a password shorter than 8 characters (with client-side validation bypassed) shows an error, and no row is inserted.
- [ ] Submitting a blank or whitespace-only name, or an invalid email, shows an error, and no row is inserted.
- [ ] After an error, the name and email fields keep their entered values and the password field is empty.
- [ ] The flash and error messages match the site theme, with no hardcoded colours.
- [ ] The landing, login, terms and privacy pages still render unchanged.
