alter table public.invites
  add column if not exists audio_path text;

alter table public.invites
  alter column youtube_video_id drop not null;

do $$
begin
  if not exists (
    select 1
    from pg_constraint
    where conname = 'invites_music_source_check'
      and conrelid = 'public.invites'::regclass
  ) then
    alter table public.invites
      add constraint invites_music_source_check
      check (
        (audio_path is null and youtube_video_id is not null)
        or (audio_path is not null and youtube_video_id is null)
      );
  end if;
end
$$;

insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values (
  'invite-audio',
  'invite-audio',
  false,
  4194304,
  array['audio/mpeg']
)
on conflict (id) do update
set public = false,
    file_size_limit = 4194304,
    allowed_mime_types = array['audio/mpeg'];
