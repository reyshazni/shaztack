#!/bin/sh
# Usage: to_html.sh diagram.txt > diagram.html   (page for the T3 Code html_render tool)
set -eu
[ -r "$1" ] || { echo "cannot read $1" >&2; exit 1; }
cat <<'HTML'
<!DOCTYPE html><html><head><meta charset="utf-8"><title>Diagram</title><style>div{overflow-x:auto}pre{margin:0;font-family:Menlo,var(--font-mono),monospace;font-size:11.5px;line-height:1.18;white-space:pre}</style></head><body><div><pre>
HTML
sed 's/&/\&amp;/g;s/</\&lt;/g;s/>/\&gt;/g' "$1"
echo '</pre></div></body></html>'
