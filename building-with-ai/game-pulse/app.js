// Ask my Edge Function for the numbers and put them on the page.
async function getGames() {
  const errorBox = document.getElementById("error");
  try {
    const res = await fetch(FUNCTION_URL);
    const data = await res.json();
    if (!res.ok || data.error) throw new Error(data.error || "status " + res.status);

    document.getElementById("games").innerHTML = data.games
      .map((g, i) => `<p class="game"><span>${i + 1}. ${g.name}</span><b>${g.players.toLocaleString()}</b></p>`)
      .join("");
    document.getElementById("updated").textContent =
      "Last updated " + new Date(data.updated).toLocaleTimeString();
    errorBox.hidden = true;
  } catch (err) {
    // Keep the old numbers on screen and say what went wrong.
    errorBox.textContent = "Can't reach Steam right now. Trying again in " + REFRESH_SECONDS + " seconds.";
    errorBox.hidden = false;
    console.log("Game Pulse error:", err.message);
  }
}

getGames();
setInterval(() => {
  if (!document.hidden) getGames(); // don't ask while the tab is hidden
}, REFRESH_SECONDS * 1000);
