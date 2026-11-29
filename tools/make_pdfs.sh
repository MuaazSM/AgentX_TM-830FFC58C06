#!/bin/sh
# Build the submission PDFs from the rendered Markdown (pandoc to HTML, then headless Chrome to PDF).
#   sh tools/make_pdfs.sh submission
set -e
cd "$(dirname "$0")/.."
OUT="${1:-submission}"
mkdir -p "$OUT" outputs/scratch/pdf
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
build() {  # src title out [class]
  html="outputs/scratch/pdf/$(basename "$3" .pdf).html"
  pandoc "$1" -f gfm-tex_math_dollars -t html5 -s --metadata title="$2" --css "$PWD/tools/pdf.css" \
    --resource-path="$(dirname "$1")" -o "$html"
  # absolute image paths so Chrome finds the figure; drop pandoc's visible title block
  sed -i '' -e "s#src=\"figures/#src=\"file://$PWD/docs/figures/#g" -e '/<header id="title-block-header">/,/<\/header>/d' "$html"
  [ -n "$4" ] && sed -i '' "s#<body>#<body class=\"$4\">#" "$html"
  "$CHROME" --headless=new --disable-gpu --no-pdf-header-footer --allow-file-access-from-files \
    --print-to-pdf="$PWD/$3" "file://$PWD/$html" >/dev/null 2>&1
  echo "wrote $3"
}
build docs/abstract.md "Abstract" "$OUT/Abstract.pdf"
build docs/architecture_note.md "Architecture Note" "$OUT/Architecture_Note.pdf" compact
build agent_card.md "Agent Card" "$OUT/Agent_Card.pdf"
