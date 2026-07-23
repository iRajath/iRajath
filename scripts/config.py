"""Central config for your animated GitHub profile.

Edit the values below, then run the scripts in scripts/.
Only USERNAME is required for the daily heatmap workflow.
"""

# Your GitHub username. This is also the name of your special profile repo
# (the repo whose name == your username renders on your profile page).
USERNAME = "iRajath"

# --- Neofetch-style info card content ---
# Keep it short. The contribution graph already covers your raw stats, so use
# these rows for the story numbers can't tell.
INFO_TITLE = "iRajath@github"
INFO_ROWS = [
    ("Now",        "Building things on the internet"),
    ("Prev",       "Previously @somewhere"),
    ("Stack",      "Python \u00b7 TypeScript \u00b7 SVG"),
    ("Highlights", "Open source \u00b7 Automation \u00b7 Design"),
]

# --- ASCII portrait tuning ---
ASCII_COLS = 100          # character grid width
ASCII_FILL = "#c9d1d9"    # single portrait color (light gray)

# --- Heatmap palette: none -> brightest ---
HEATMAP_PALETTE = [
    "#161b22", "#0e4429", "#006d32", "#26a641", "#39d353", "#69f0a0",
]
