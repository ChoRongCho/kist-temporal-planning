#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

if (( $# == 0 )); then
  set -- -synctex=1 -interaction=nonstopmode -file-line-error main.tex
fi

if command -v xelatex >/dev/null 2>&1; then
  compiler=(xelatex)
else
  if ! command -v xetex >/dev/null 2>&1 || ! kpsewhich xelatex.ini >/dev/null; then
    printf '%s\n' 'XeLaTeX or XeTeX with the XeLaTeX format sources is required.' >&2
    exit 1
  fi

  format_dir="$(mktemp -d "${TMPDIR:-/tmp}/tpmcts-experiments-xelatex.XXXXXXXX")"
  trap 'rm -rf -- "$format_dir"' EXIT
  if ! xetex -ini -jobname=xelatex -progname=xelatex -interaction=nonstopmode \
    -halt-on-error -output-directory="$format_dir" '*xelatex.ini' > "$format_dir/init-output.log"; then
    cat -- "$format_dir/init-output.log" >&2
    exit 1
  fi
  compiler=(xetex -progname=xelatex "-fmt=$format_dir/xelatex.fmt")
fi

# A fresh build needs three passes for the contents and page references to settle.
for pass in 1 2 3; do
  "${compiler[@]}" -halt-on-error -recorder "$@"
done
