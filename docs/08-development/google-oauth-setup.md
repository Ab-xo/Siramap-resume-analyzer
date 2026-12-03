# Google OAuth Setup

The app runs Google OAuth through the FastAPI backend. Google users are stored in the application's PostgreSQL `public.users` table; this flow does not create Supabase Auth users.

## Google Cloud setup

1. In [Google Cloud Console](https://console.cloud.google.com/), select or create a project.
2. Configure the OAuth consent screen. While the app is in **Testing**, add the Google accounts that should be able to sign in as test users.
3. Create an OAuth client ID with application type **Web application**.
4. Add this exact URI under **Authorized redirect URIs**:

   ```text
   http://localhost:8000/api/v1/auth/google/callback
   ```

5. Copy the client ID and client secret into the project-root `.env`:

   ```dotenv
   GOOGLE_CLIENT_ID=your-client-id
   GOOGLE_CLIENT_SECRET=your-client-secret
   GOOGLE_REDIRECT_URI=http://localhost:8000/api/v1/auth/google/callback
   FRONTEND_URL=http://localhost:5173
   ```

   Keep the client secret server-side. Do not name it with a `VITE_` prefix or commit `.env`.

## Restart and test locally

From the project root, recreate the API so it reads the updated environment:

```powershell
docker compose up -d --no-deps --force-recreate api
docker compose logs -f --tail=100 api
```

Open the frontend at `http://localhost:5173/auth` and choose **Continue with Google**. The API checks OAuth state, exchanges Google's authorization code, requires a verified email, then creates or links the app user and starts a session.

For production, register the HTTPS API callback URI in Google Cloud and set `GOOGLE_REDIRECT_URI` and `FRONTEND_URL` to the corresponding production URLs.
