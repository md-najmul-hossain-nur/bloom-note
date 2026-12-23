alter table public.invites
  add column if not exists youtube_title text not null default 'A song picked for you';

alter table public.invites
  alter column youtube_title drop default;
