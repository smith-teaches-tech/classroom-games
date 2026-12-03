# Game Pulse

## What it does
Shows how many people are playing 3 Steam games right now, most players first. Updates every 60 seconds.

## How the data moves
My page (GitHub Pages) → my Edge Function `live-data` (Supabase) → Steam's API, and back.

## My API
Steam GetNumberOfCurrentPlayers. No key needed.
Secret in Supabase: `API_URL` = `https://api.steampowered.com/ISteamUserStats/GetNumberOfCurrentPlayers/v1/?appid=`

## What my helper sends back
games: name and players for each game, sorted. updated: the time.

## Files
- index.html: what's on the page
- style.css: how it looks
- config.js: my Edge Function's web address and the refresh time
- app.js: asks my Edge Function, shows the numbers, asks again every 60 seconds
- The Edge Function code lives in Supabase, not here.
