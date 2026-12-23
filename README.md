# Little Note

Little Note is a phone-first way to send a personal Note or Date Invite. A sender writes a message, chooses flowers and an MP3 music clip, can add a photo, verifies their email, and shares a private link. Music plays without showing a video. Note receivers can optionally send a reply; Date Invite receivers can answer Yes or No and optionally suggest a time. Replies go to the sender's verified email address.

The Story template is still being prepared and remains unavailable.

## What you need

- Node.js 20.9 or newer and npm.
- A Supabase project for the database and private photo/audio storage.
- A Gmail account with 2-Step Verification and a Google app password for email.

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
2. Run the SQL files in `supabase/migrations/` in filename order. The migrations create the private tables, rate-limit function and photo bucket; add the saved song clip end time; add Note template and optional reply support; store the selected song title; and add the private MP3 bucket and audio-only music source.
3. In Supabase project settings, copy the Project URL and the `service_role` key into `NEXT_PUBLIC_SUPABASE_URL` and `SUPABASE_SERVICE_ROLE_KEY` in `.env.local`.
4. Keep the service-role key server-side only. Never add it to a `NEXT_PUBLIC_` variable or browser code.

## Connect email and audio uploads

1. In your Google Account, enable 2-Step Verification and create an app password. Use the Gmail address and app password for SMTP; do not use your regular Gmail password.
   - Locally, set `GMAIL_USER=your-address@gmail.com` and `GMAIL_APP_PASSWORD=your-16-character-app-password` in `.env.local`.
   - On Vercel, add `GMAIL_USER` and `GMAIL_APP_PASSWORD` under **Project Settings → Environment Variables**, then redeploy.
   - These are server-only secrets. Do not prefix them with `NEXT_PUBLIC_`. Verification codes expire after 10 minutes, allow five incorrect attempts, and can be resent once per 60 seconds. Daily sending limits are 10 per recipient address, 50 per IP address, and 400 emails total, including replies.
2. Generate an application secret in PowerShell with `py -3 -c "import secrets; print(secrets.token_urlsafe(32))"` and put the result in `APP_TOKEN_SECRET`.
3. Keep all keys in `.env.local`. Restart `npm run dev` after changing environment variables.
4. Senders can upload an MP3 they have permission to use. Audio files are limited to 4 MB and stored in a private Supabase bucket; no YouTube API key is needed for new invitations.

Until these services are configured, their screens display setup errors and creating a live invitation will not work.

## Database and privacy

- Invitation URLs contain a random, unguessable token; only its hash is stored in Supabase.
- Invitations expire after 30 days. The receiver API does not return the sender's email.
- Photos are resized, converted to WebP, stored in a private bucket, and served through short-lived signed URLs.
- MP3 files are stored in a private bucket and served through short-lived signed URLs. New invitations play only the selected audio clip; existing YouTube-based invitations retain their original player.
- Email codes, invite creation, photo/audio uploads, and replies are rate-limited.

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
5. Test email verification, MP3 upload and audio-only playback, photo upload, Date Invite replies, Note creation, and both Note reply choices (send a reply or finish without replying) on the deployed URL.

Do not add billing or upgrade a provider plan without checking with the account owner first. Free-plan limits and availability are controlled by each provider.

## Checks

```powershell
npm run lint
npm run build
```
