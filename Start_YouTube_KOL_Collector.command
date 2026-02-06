#!/bin/zsh
cd "/Users/charles/Documents/codex_vibe_coding/skillwithSpreadSheet" || exit 1
python3 "/Users/charles/Documents/codex_vibe_coding/skillwithSpreadSheet/scripts/youtube_gui.py" &
sleep 1
open "http://127.0.0.1:5177"
