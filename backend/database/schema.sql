-- Enable UUID extension
create extension if not exists "uuid-ossp";

-- 1. Leaders Table
create table public.leaders (
  id uuid default uuid_generate_v4() primary key,
  name text not null,
  role text,
  company text,
  linkedin_url text,
  youtube_query text,
  created_at timestamp with time zone default timezone('utc'::text, now()) not null
);

-- 2. Content Sources (Where the data came from)
create table public.content_items (
  id uuid default uuid_generate_v4() primary key,
  leader_id uuid references public.leaders(id) on delete cascade,
  source_type text check (source_type in ('youtube', 'linkedin', 'spotify')),
  external_id text, -- Video ID or Post URL
  title text,
  url text,
  full_text text, -- Transcript or Post Body
  published_at timestamp with time zone,
  created_at timestamp with time zone default timezone('utc'::text, now()) not null,
  unique(leader_id, external_id) -- Prevent duplicates
);

-- 3. Extracted Insights (The Gold Mines)
create table public.insights (
  id uuid default uuid_generate_v4() primary key,
  content_item_id uuid references public.content_items(id) on delete cascade,
  quote text not null,
  topic text,
  sentiment text,
  context text,
  tags text[], -- Array of strings
  created_at timestamp with time zone default timezone('utc'::text, now()) not null
);

-- RLS Policies (Simple for now: Public Read, Auth Write)
alter table public.leaders enable row level security;
alter table public.content_items enable row level security;
alter table public.insights enable row level security;

create policy "Enable read access for all users" on public.leaders for select using (true);
create policy "Enable read access for all users" on public.content_items for select using (true);
create policy "Enable read access for all users" on public.insights for select using (true);

-- Insert Initial Leaders
insert into public.leaders (name, role, company, linkedin_url) values
('Vishal Salvi', 'CISO', 'Infosys', 'https://www.linkedin.com/in/vishal-salvi-095a563/'),
('Saket Modi', 'CEO', 'Safe Security', 'https://www.linkedin.com/in/saketmodi/'),
('Trishneet Arora', 'CEO', 'TAC Security', 'https://www.linkedin.com/in/trishneetarora/'),
('Rahul Tyagi', 'Co-founder', 'Safe Security', 'https://www.linkedin.com/in/rahultyagihacking/'),
('Sunny Vaghela', 'Director', 'Tech Defence', 'https://www.linkedin.com/in/sunnyvaghela/');
