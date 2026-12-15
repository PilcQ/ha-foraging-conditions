#!/usr/bin/env bash
# Copy the latest Foraging Conditions Card release into the integration.
set -euo pipefail
repo="PilcQ/foraging-conditions-card"
tag=$(curl -fsSL "https://api.github.com/repos/$repo/releases/latest" | jq -r .tag_name)
dest="custom_components/foraging_conditions/frontend/foraging-conditions-card.js"
curl -fsSL "https://raw.githubusercontent.com/$repo/$tag/foraging-conditions-card.js" -o "$dest"
echo "Bundled card updated to $tag"
