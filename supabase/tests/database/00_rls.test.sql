-- Every table in public has row level security enabled. Generic: it holds with zero tables
-- and fails as soon as a migration adds a table without `enable row level security`.
begin;
select plan(1);

select is_empty(
  $$ select c.relname from pg_class c join pg_namespace n on n.oid = c.relnamespace
     where n.nspname = 'public' and c.relkind in ('r', 'p') and not c.relrowsecurity $$,
  'every table in public has RLS enabled'
);

select * from finish();
rollback;
