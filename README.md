# ZHEN HAI NIE's Notebook

A personal blog built with Django for Project 3. It has a warm, editorial
design, a public homepage that introduces the author, and a complete writing
flow: signed-in authors can publish and edit their own posts, while visitors
can read everything without an account.

![The public homepage](docs/screenshots/home-desktop.png)

## What the site does

- **Public homepage** — introduces the author, says what they write about,
  and lists every post with its title and date, newest first.
- **Public post pages** — show the full text to anyone, signed in or not.
- **Publishing** — a signed-in user gets a separate "New post" form. Saving
  creates exactly one `BlogPost` and sets its `owner` to that user.
- **Editing** — the "Edit post" form loads the existing title and text and
  updates the same record. It never creates a replacement post.
- **Ownership checks** — only the owner can edit a post. Another signed-in
  user gets a 403 page before the edit form is processed; the post is left
  unchanged.
- **Django admin** — the blog author can manage posts at `/admin/`. A post
  added there is automatically owned by the admin who created it.
- **Responsive, accessible front end** — mobile and desktop layouts, visible
  keyboard focus, semantic headings, skip link, labeled forms, reduced-motion
  support, and no external fonts or images to load.

## Quick start

Requires **Python 3.10+**. The project was developed with Python 3.12 and
Django 5.2.20.

On Windows PowerShell, from the folder that contains `manage.py`:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_blog
.\.venv\Scripts\python.exe manage.py runserver
```

On macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_blog
python manage.py runserver
```

Open <http://127.0.0.1:8000/>.

`seed_blog` creates the demo accounts and two starter posts. It is safe to run
again: existing accounts and posts are not duplicated or overwritten. It only
adds the starter posts when the database has no posts yet.

### Demo accounts

| Role | Username | Password | What it can do |
| --- | --- | --- | --- |
| Site owner / superuser | `zhenhainie` | `blogdemo123` | Write posts, edit their own posts, sign in to Django admin |
| Second author | `kai` | `blogdemo123` | Write posts, edit their own posts; cannot edit the site owner's posts |

Django admin: <http://127.0.0.1:8000/admin/>

These are demo passwords for a local course project. Change them before
putting the site online. To create the accounts with a different password:

```powershell
.\.venv\Scripts\python.exe manage.py seed_blog --password "a-better-password"
```

The password option only affects newly created accounts. Use
`python manage.py changepassword zhenhainie` to change an existing password.

### Starting from an empty database

Delete `db.sqlite3`, then run:

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_blog
```

Alternatively, create an account yourself with `python manage.py
createsuperuser`, sign in to the admin, and add posts there.

## Trying the access rules

The three scenarios from the brief can be checked by hand:

1. **Guest** — open `/` and any `/post/<id>/` page. Everything is readable
   without signing in. Going to `/post/new/` or `/post/2/edit/` redirects to
   the sign-in page.
2. **ZHEN HAI NIE** — sign in as `zhenhainie`, publish a post, then edit its
   title. The homepage and the post page show the new title on the same post.
3. **Kai** — sign out, sign in as `kai`, and open `/post/2/edit/`. The 403
   page says "This entry isn't yours to edit." and the post is unchanged.

The page flow in short:

```text
Guest → /                    → read every post
Guest → /post/new/           → /accounts/login/?next=/post/new/
Guest → /post/2/edit/        → /accounts/login/?next=/post/2/edit/
Owner → /post/new/           → save → /post/<new id>/
Owner → /post/2/edit/        → save → /post/2/  (same record, new title/text)
Kai   → /post/2/edit/        → 403, no form processed
```

The signed-out redirects and the 403 check are covered by automated tests.

## URLs

| URL | What it is | Who can open it |
| --- | --- | --- |
| `/` | Homepage and all posts | Everyone |
| `/post/<id>/` | Full post | Everyone |
| `/post/new/` | New post form | Signed-in users |
| `/post/<id>/edit/` | Edit form | The post's owner only |
| `/accounts/login/` | Sign-in page | Everyone |
| `/accounts/logout/` | Sign out (POST only) | Signed-in users |
| `/admin/` | Django admin | Staff users |

## Tests

```powershell
.\.venv\Scripts\python.exe manage.py test blogs
```

The suite has 17 tests covering public reading, homepage ordering, the
new-post owner assignment, in-place editing, guest redirects, the 403 refusal
for another user, visibility of the edit button, blank form validation,
POST-only logout, the login form, the custom 404 page, and adding a post in
the Django admin. The latest run ends with:

```text
Ran 17 tests
OK
```

## Screenshots

All screenshots were taken from the running site with Microsoft Edge.

| Page | Desktop | Mobile |
| --- | --- | --- |
| Public homepage | [home-desktop.png](docs/screenshots/home-desktop.png) | [home-mobile.png](docs/screenshots/home-mobile.png) |
| Full mobile homepage | — | [home-mobile-full.png](docs/screenshots/home-mobile-full.png) |
| Signed-in homepage (ZHEN HAI NIE) | [home-author.png](docs/screenshots/home-author.png) | [home-mobile-author.png](docs/screenshots/home-mobile-author.png) |
| Post detail | [post-detail-desktop.png](docs/screenshots/post-detail-desktop.png) | [post-detail-mobile.png](docs/screenshots/post-detail-mobile.png) |
| Signed-in post detail with Edit button | [post-detail-author.png](docs/screenshots/post-detail-author.png) | — |
| New post form | [post-new-desktop.png](docs/screenshots/post-new-desktop.png) | — |
| Edit post form (existing content loaded) | [post-edit-desktop.png](docs/screenshots/post-edit-desktop.png) | — |
| Kai's edit attempt refused | [edit-refused.png](docs/screenshots/edit-refused.png) | — |
| Sign-in page | [login-desktop.png](docs/screenshots/login-desktop.png) | [login-mobile.png](docs/screenshots/login-mobile.png) |

## How the project is organized

```text
personal-blog/
├── Blog/                         Django project configuration
│   ├── settings.py
│   └── urls.py                   admin + blog URLs, custom error handlers
├── blogs/                        The blogs app
│   ├── models.py                 BlogPost
│   ├── forms.py                  PostCreateForm, PostEditForm, LoginForm
│   ├── views.py                  home, detail, create, edit, sign out, errors
│   ├── urls.py                   app routes
│   ├── admin.py                  admin list/search/filter setup
│   ├── tests.py                  17 access-rule and flow tests
│   ├── site_profile.py           author name, headline, bio, topics
│   ├── migrations/
│   ├── management/commands/
│   │   └── seed_blog.py          demo accounts, two starter posts
│   ├── static/blogs/
│   │   ├── css/site.css
│   │   ├── js/site.js
│   │   └── favicon.svg
│   └── templates/
│       ├── blogs/                base, home, post detail, post form
│       ├── registration/login.html
│       ├── 403.html
│       └── 404.html
├── docs/screenshots/
├── requirements.txt
├── manage.py
└── README.md
```

## Data model

`BlogPost` lives in the `blogs` app inside the `Blog` project:

| Field | Type | Purpose |
| --- | --- | --- |
| `title` | `CharField(max_length=200)` | Article heading |
| `text` | `TextField` | Full article, stored as plain text |
| `date_added` | `DateTimeField(auto_now_add=True)` | When it was created |
| `owner` | `ForeignKey(User, on_delete=CASCADE)` | The user who wrote it |

Posts are ordered by `date_added` descending, then by id descending as a
tie-breaker. The owner relationship is stored in SQLite and survives page
reloads and server restarts.

## Design notes

- **Editorial, not generic** — a paper-toned background, Palatino-style
  display type, serif reading text, a terracotta accent, and a tilted author
  card create the feel of a personal notebook rather than a dashboard.
- **The author is visible** — the homepage introduces ZHEN HAI NIE, says what
  they write about, and repeats the same voice in the journal cards.
- **Reading comes first** — full post text sits on a narrow, generous
  measure with a drop cap, while the chrome stays quiet.
- **Writing is a separate mode** — the new/edit pages use a two-column layout
  with a calm form panel and a sticky explanation, so they feel like a
  writing desk rather than the public page.
- **Clear ownership feedback** — the owner sees an Edit button; another
  signed-in user sees "Only the author can edit this entry." instead. Trying
  the edit URL anyway produces the 403 page.
- **Mobile** — the hero stacks, cards become one column, the top navigation
  collapses, and action buttons become full width.
- **No external dependencies in the front end** — no CDN fonts, no icon
  library, no JavaScript required to read or submit any form. The small
  `site.js` file only adds a header shadow and dismissible notices.

## Making it your own

- **Your name and introduction** — edit `blogs/site_profile.py`. It holds the
  display name, headline, intro, bio, topics, and location shown on the
  homepage. The demo superuser handle is `zhenhainie`; change it in
  `blogs/management/commands/seed_blog.py` if you prefer another username.
- **Colors and type** — edit the CSS custom properties at the top of
  `blogs/static/blogs/css/site.css`.
- **Starter posts** — edit `POSTS` in
  `blogs/management/commands/seed_blog.py`, or manage posts directly in the
  admin.
- **Admin branding** — the admin header is set at the bottom of
  `blogs/admin.py`.

## Notes for deployment

The project is configured for local development out of the box. Before a
public deployment:

- set `DJANGO_SECRET_KEY` to a strong secret;
- set `DJANGO_DEBUG=false`;
- set `DJANGO_ALLOWED_HOSTS` to the real host names;
- change the demo passwords;
- run `python manage.py collectstatic` and serve the collected static files
  with the web server.

SQLite is used for simplicity. For a larger deployment, switch to a
production database in `Blog/settings.py`. The current tests and page flow do
not depend on SQLite-specific behaviour.

## Assignment alignment

| Requirement in the brief | Where it is handled |
| --- | --- |
| Django project `Blog`, app `blogs` | `Blog/`, `blogs/` |
| `BlogPost` with title, text, date_added, owner | `blogs/models.py` |
| Homepage introduces the author | `blogs/site_profile.py`, `blogs/templates/blogs/home.html` |
| All posts listed by date with title | `HomeView`, homepage journal section |
| Public access to the homepage and full posts | `HomeView`, `PostDetailView`; no login mixin |
| Separate new and edit forms | `PostCreateView` + `PostCreateForm`, `PostUpdateView` + `PostEditForm` |
| New post owner is the signed-in user | `PostCreateView.form_valid` |
| Edit updates the same post | `PostUpdateView` uses the existing `BlogPost` instance |
| Guests must sign in to add/edit | `LoginRequiredMixin` |
| Another account is refused before the form is processed | `PostUpdateView.test_func` + 403 handler |
| Superuser and two starter posts | `seed_blog` management command |
| README with local run instructions | This file |
