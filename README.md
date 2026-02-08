# cv-transformer

Transform the CV into something lol :)

# Authentication

After login/ or register/, the backend will set access-token and refresh-token cookie (HttpOnly, Secure in prod). Then, it will authenticate user using access-token, refresh-token is used to retrieve a new access-token when it expired. Refresh token is stored in database.
