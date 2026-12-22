alter table public.invites
  add column if not exists song_end_seconds integer;

update public.invites
set song_end_seconds = song_start_seconds + song_length_seconds
where song_end_seconds is null;

alter table public.invites
  alter column song_end_seconds set not null;

do $$
begin
  if not exists (
    select 1
    from pg_constraint
    where conname = 'invites_song_clip_end_check'
      and conrelid = 'public.invites'::regclass
  ) then
    alter table public.invites
      add constraint invites_song_clip_end_check
      check (song_end_seconds = song_start_seconds + song_length_seconds);
  end if;
end
$$;
