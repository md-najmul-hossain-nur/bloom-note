create extension if not exists pgcrypto;

create table if not exists public.rate_limits (
  key text primary key,
  window_started_at timestamptz not null default now(),
  hits integer not null default 0
);

create or replace function public.consume_rate_limit(
  p_key text,
  p_limit integer,
  p_window_seconds integer
) returns boolean
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  current_hits integer;
begin
  insert into public.rate_limits (key, window_started_at, hits)
  values (p_key, now(), 1)
  on conflict (key) do update
  set
    window_started_at = case
      when public.rate_limits.window_started_at <= now() - make_interval(secs => p_window_seconds)
        then now()
      else public.rate_limits.window_started_at
    end,
    hits = case
      when public.rate_limits.window_started_at <= now() - make_interval(secs => p_window_seconds)
        then 1
      else public.rate_limits.hits + 1
    end
  returning hits into current_hits;

  return current_hits <= p_limit;
end;
$$;

create table if not exists public.sender_email_codes (
  sender_email text primary key,
  code_hash text not null,
  expires_at timestamptz not null,
  attempts integer not null default 0,
  consumed_at timestamptz,
  created_at timestamptz not null default now()
);

create or replace function public.record_sender_email_code_attempt(
  p_sender_email text,
  p_code_hash text
) returns boolean
language plpgsql
security definer
set search_path = public, pg_temp
as $$
begin
  update public.sender_email_codes
  set attempts = attempts + 1
  where sender_email = p_sender_email
    and code_hash = p_code_hash
    and consumed_at is null
    and expires_at > now()
    and attempts < 5;

  return found;
end;
$$;

create or replace function public.consume_sender_email_code(
  p_sender_email text,
  p_code_hash text
) returns boolean
language plpgsql
security definer
set search_path = public, pg_temp
as $$
begin
  update public.sender_email_codes
  set consumed_at = now()
  where sender_email = p_sender_email
    and code_hash = p_code_hash
    and consumed_at is null
    and expires_at > now()
    and attempts < 5;

  return found;
end;
$$;

create table if not exists public.sender_sessions (
  token_hash text primary key,
  sender_email text not null,
  expires_at timestamptz not null,
  created_at timestamptz not null default now()
);

create table if not exists public.invites (
  id uuid primary key default gen_random_uuid(),
  token_hash text not null unique,
  sender_email text not null,
  sender_name text not null,
  receiver_name text not null,
  message text not null,
  photo_path text,
  photo_shape text not null default 'portrait' check (photo_shape in ('square', 'portrait', 'story')),
  flower_id text not null,
  youtube_video_id text not null,
  song_start_seconds integer not null default 0 check (song_start_seconds >= 0),
  song_length_seconds integer not null check (song_length_seconds between 15 and 60),
  song_end_seconds integer not null,
  date_mode text not null check (date_mode in ('sender', 'receiver', 'none')),
  proposed_at timestamptz,
  created_at timestamptz not null default now(),
  expires_at timestamptz not null default (now() + interval '30 days'),
  check ((date_mode = 'sender' and proposed_at is not null) or date_mode <> 'sender'),
  constraint invites_song_clip_end_check
    check (song_end_seconds = song_start_seconds + song_length_seconds)
);

create index if not exists invites_sender_created_idx
  on public.invites (sender_email, created_at desc);
create index if not exists invites_expiry_idx
  on public.invites (expires_at);

create table if not exists public.invitation_replies (
  id uuid primary key default gen_random_uuid(),
  invite_id uuid not null unique references public.invites(id) on delete cascade,
  answer text not null check (answer in ('yes', 'no')),
  free_time timestamptz,
  note text,
  created_at timestamptz not null default now(),
  notification_sent_at timestamptz
);

alter table public.rate_limits enable row level security;
alter table public.sender_email_codes enable row level security;
alter table public.sender_sessions enable row level security;
alter table public.invites enable row level security;
alter table public.invitation_replies enable row level security;

revoke all on public.rate_limits, public.sender_email_codes, public.sender_sessions,
  public.invites, public.invitation_replies from anon, authenticated;
grant all on public.rate_limits, public.sender_email_codes, public.sender_sessions,
  public.invites, public.invitation_replies to service_role;
revoke all on function public.consume_rate_limit(text, integer, integer) from public, anon, authenticated;
grant execute on function public.consume_rate_limit(text, integer, integer) to service_role;
revoke all on function public.record_sender_email_code_attempt(text, text) from public, anon, authenticated;
grant execute on function public.record_sender_email_code_attempt(text, text) to service_role;
revoke all on function public.consume_sender_email_code(text, text) from public, anon, authenticated;
grant execute on function public.consume_sender_email_code(text, text) to service_role;

insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values (
  'invite-photos',
  'invite-photos',
  false,
  5242880,
  array['image/jpeg', 'image/png', 'image/webp']
)
on conflict (id) do update
set public = false, file_size_limit = 5242880,
    allowed_mime_types = array['image/jpeg', 'image/png', 'image/webp'];
