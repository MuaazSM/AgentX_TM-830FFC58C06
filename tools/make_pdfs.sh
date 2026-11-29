#!/bin/sh
# Build the submission PDFs from the rendered print HTML (docs/print/*.html, styled by docs/assets/print.css)
# with headless Chrome: A4 from the CSS @page rule, backgrounds on, the stylesheet's own margins and footer.
# Also builds the full-size A3 figure from docs/figures/figure1_live_loop.png.
#   sh tools/make_pdfs.sh submission
# Fails if a page count is off or the abstract's rendered text is over 480 words (pdftotext | wc -w).
set -e
cd "$(dirname "$0")/.."
OUT="${1:-submission}"
mkdir -p "$OUT" outputs/scratch/pdf
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
pdf() {  # html out
  "$CHROME" --headless=new --disable-gpu --no-pdf-header-footer --allow-file-access-from-files \
    --print-to-pdf="$PWD/$2" "file://$PWD/$1" >/dev/null 2>&1
  echo "wrote $2"
}
pages() { pdfinfo "$1" | awk '/^Pages:/ {print $2}'; }

pdf docs/print/abstract.html "$OUT/Abstract.pdf"
pdf docs/print/architecture_note.html "$OUT/Architecture_Note.pdf"
pdf docs/print/agent_card.html "$OUT/Agent_Card.pdf"

fig=outputs/scratch/pdf/figure_a3.html
cat > "$fig" <<EOF
<!doctype html><html><head><meta charset="utf-8"><title>Figure 1. Live loop</title>
<style>@page{size:A3 landscape;margin:8mm}html{-webkit-print-color-adjust:exact;print-color-adjust:exact}body{margin:0}
img{display:block;width:100%;height:auto;max-height:281mm;object-fit:contain}</style></head>
<body><img src="file://$PWD/docs/figures/figure1_live_loop.png" alt="Figure 1. Live loop"></body></html>
EOF
pdf "$fig" "$OUT/Architecture_Figure_A3.pdf"

fail=0
check() {  # file min max
  n=$(pages "$1")
  if [ "$n" -lt "$2" ] || [ "$n" -gt "$3" ]; then echo "FAIL $1: $n pages (want $2-$3)"; fail=1; else echo "ok   $1: $n page(s)"; fi
}
check "$OUT/Abstract.pdf" 1 1
check "$OUT/Architecture_Note.pdf" 1 1
check "$OUT/Agent_Card.pdf" 2 3
check "$OUT/Architecture_Figure_A3.pdf" 1 1
w=$(pdftotext "$OUT/Abstract.pdf" - | wc -w | tr -d ' ')
if [ "$w" -gt 480 ]; then echo "FAIL Abstract.pdf: $w words (limit 480)"; fail=1; else echo "ok   Abstract.pdf: $w words (limit 480)"; fi
exit $fail
