# Little Note

Little Note is a phone-first way to send a personal Note or Date Invite. A sender writes a message, chooses flowers and a YouTube song, can add a photo, verifies their email, and shares a private link. Note receivers can optionally send a reply; Date Invite receivers can answer Yes or No and optionally suggest a time. Replies go to the sender's verified email address.

The Story template is still being prepared and remains unavailable.

## What you need

- Node.js 20.9 or newer and npm.
- A Supabase project for the database and private photo storage.
- A Resend account and a verified sender address for email.
- A YouTube Data API key for song search.

The providers may offer free plans, but limits and prices can change. Check each provider's current terms and do not enable paid features unless you approve the cost.

## Run it on Windows

Open PowerShell in the folder containing `flower-invite`:

```powershell
cd .\flower-invite
npm install
Copy-Item .env.example .env.local
notepad .env.local
npm run dev
```

Open http://localhost:3000. If `npm` is not recognized in this setup, add the portable Node install used for this project to the current PowerShell session before running those commands:

```powershell
$env:PATH = "$env:LOCALAPPDATA\Programs\node-v26.15.1-win-x64;$env:PATH"
```

Do not share `.env.local`, API keys, or the Supabase service-role key. It is ignored by Git.

## Connect Supabase

1. Create a Supabase project and open its SQL Editor.
2. Run the SQL files in `supabase/migrations/` in filename order. The first migration creates the private tables, rate-limit function, and photo bucket; the second adds and backfills the saved song clip end time; the third adds Note template and optional reply support.
3. In Supabase project settings, copy the Project URL and the `service_role` key into `NEXT_PUBLIC_SUPABASE_URL` and `SUPABASE_SERVICE_ROLE_KEY` in `.env.local`.
4. Keep the service-role key server-side only. Never add it to a `NEXT_PUBLIC_` variable or browser code.

## Connect email and song search

1. In Resend, create an API key and configure a sender address/domain that Resend has verified.
   - Locally, put the key in `RESEND_API_KEY` and the verified sender, for example `Little Note <hello@your-domain.com>`, in `RESEND_FROM` in `.env.local`.
   - On Vercel, add both `RESEND_API_KEY` and `RESEND_FROM` under **Project Settings → Environment Variables**, then redeploy.
   - Keep the API key server-only. For sending to other people, Resend may require a domain you control and verify; check before buying a domain or upgrading a plan.
2. In Google Cloud, enable YouTube Data API v3 and create an API key. Restrict it to that API.
   - Locally, put the key on the `YOUTUBE_DATA_API_KEY=` line in `.env.local`.
   - On Vercel, add `YOUTUBE_DATA_API_KEY` in **Project Settings → Environment Variables** and redeploy.
   - This is a server-only variable: do not rename it to `NEXT_PUBLIC_YOUTUBE_DATA_API_KEY` or read it in browser code.
3. Generate an application secret in PowerShell with `py -3 -c "import secrets; print(secrets.token_urlsafe(32))"` and put the result in `APP_TOKEN_SECRET`.
4. Keep all keys in `.env.local`. Restart `npm run dev` after changing environment variables.
   - In local development, song search can use a process-local rate limit without Supabase. Production song search requires Supabase so its rate limits work across server instances.

Until these services are configured, their screens display setup errors and creating a live invitation will not work.

## Database and privacy

- Invitation URLs contain a random, unguessable token; only its hash is stored in Supabase.
- Invitations expire after 30 days. The receiver API does not return the sender's email.
- Photos are resized, converted to WebP, stored in a private bucket, and served through short-lived signed URLs.
- Email codes, invite creation, photo uploads, song searches, and replies are rate-limited.

## Flower assets

The seven selectable flowers and their videos are in [`public/flowers/`](./public/flowers/). Four source scripts export real animation. The other three are still artworks, so their original artwork is preserved with a subtle fade-in and brightness breathing loop. Creator usernames are unchanged.

To add another flower:

1. Add its 1080×1920 MP4 and thumbnail to `public/flowers/`.
2. Add its typed ID and catalog entry in [`src/lib/flowers.ts`](./src/lib/flowers.ts), including the asset paths and the time (in seconds) where its repeatable loop begins.
3. Keep the video at its natural 9:16 aspect ratio; do not stretch it or send it through an upload service that recompresses it.

The original Python files and lossless render masters are kept outside this Next.js project.

## Deploy to Vercel

1. Create a private GitHub repository containing the `flower-invite` folder (not the whole parent folder).
2. Import that repository into Vercel and select the Next.js framework.
3. Add the same environment variables from `.env.local` in the Vercel project settings. Set `NEXT_PUBLIC_SITE_URL` to the final HTTPS website URL.
4. Make sure the Supabase migration has been run, then deploy.
5. Test email verification, song search, photo upload, Date Invite replies, Note creation, and both Note reply choices (send a reply or finish without replying) on the deployed URL.

Do not add billing or upgrade a provider plan without checking with the account owner first. Free-plan limits and availability are controlled by each provider.

## Checks

```powershell
npm run lint
npm run build
```
