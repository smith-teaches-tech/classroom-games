// Where my Edge Function lives. This is a web address, not a key.
// Safe to put on GitHub: anyone can call it, and it only sends back game numbers.
const FUNCTION_URL = "https://YOUR-PROJECT-ID.supabase.co/functions/v1/live-data";

// How often to ask for new numbers, in seconds.
const REFRESH_SECONDS = 60;
