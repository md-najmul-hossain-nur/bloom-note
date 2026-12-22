alter table public.invites
  add column if not exists template text not null default 'date';

do $$
begin
  if not exists (
    select 1
    from pg_constraint
    where conname = 'invites_template_check'
      and conrelid = 'public.invites'::regclass
  ) then
    alter table public.invites
      add constraint invites_template_check
      check (template in ('date', 'story', 'note'));
  end if;
end
$$;

alter table public.invitation_replies
  drop constraint if exists invitation_replies_answer_check;

alter table public.invitation_replies
  add constraint invitation_replies_answer_check
  check (answer in ('yes', 'no', 'note'));

alter table public.invitation_replies
  drop constraint if exists invitation_replies_note_answer_check;

alter table public.invitation_replies
  add constraint invitation_replies_note_answer_check
  check (answer <> 'note' or (note is not null and length(btrim(note)) > 0));
