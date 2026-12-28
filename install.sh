#!/usr/bin/env bash
set -euo pipefail

if (( $# > 1 )); then
    printf 'Usage: %s [theme-directory]\n' "$0" >&2
    exit 2
fi

project_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
theme_dir="${1:-"$HOME/.themes"}"
mkdir -p -- "$theme_dir"
for theme in NeoCrystal NeoCrystal-hdpi NeoCrystal-xhdpi; do
    cp -R -- "$project_dir/$theme" "$theme_dir/"
    printf 'Installed %s in %s/%s\n' "$theme" "$theme_dir" "$theme"
done
