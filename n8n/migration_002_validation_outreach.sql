-- Run this in Supabase Studio -> SQL Editor once, to add the new columns
-- needed for the Validation and Outreach steps (Aug 7 scope addition).
alter table leads add column if not exists recipient_email text;
alter table leads add column if not exists validated boolean;
alter table leads add column if not exists validation_notes text;
