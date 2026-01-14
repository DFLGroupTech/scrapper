-- Run this in your Supabase SQL Editor to fix the "500 Internal Server Error"

-- 1. Add missing columns for the scraper
ALTER TABLE leaders ADD COLUMN IF NOT EXISTS linkedin_url text;
ALTER TABLE leaders ADD COLUMN IF NOT EXISTS keywords text[];

-- 2. Make Role and Company optional (nullable)
ALTER TABLE leaders ALTER COLUMN role DROP NOT NULL;
ALTER TABLE leaders ALTER COLUMN company DROP NOT NULL;
