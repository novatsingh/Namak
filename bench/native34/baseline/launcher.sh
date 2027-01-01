#!/usr/bin/env bash
# Convenience adapter only. File enumeration uses find. The native program
# handles all literal and regex matching, counts, numbers and path prefixes.
set -u
usage() {
    printf '%s\n' 'NamakSearch 0.2.0  /  Namak 0.31' 'Usage: namaksearch [-F|-E] [-c|-n|-q] [-r] [--] PATTERN PATH' \
      '  -F  literal (default)    -E  byte regex     -r  directory tree' \
      '  -c  matching lines       -n  line numbers   -q  status only'
}
mode=0; regex=0; recursive=0
while (( $# )); do
    case "$1" in
        --help|-h) usage; exit 0;;
        --version) echo 'NamakSearch 0.2.0 / Namak 0.31'; exit 0;;
        --) shift; break;;
        -F) regex=0;; -E|--regex) regex=4;;
        -r|--recursive) recursive=1;;
        -c|--count) mode=1;; -n|--line-number) mode=2;; -q|--quiet) mode=3;;
        -*) usage >&2; exit 2;;
        *) break;;
    esac
    shift
done
if [[ $# != 2 || -z $1 || $1 == *$'\n'* ]]; then usage >&2; exit 2; fi
here=${BASH_SOURCE[0]%/*}
[[ "$here" == "${BASH_SOURCE[0]}" ]] && here=.
bin="$here/bin/namaksearch"
path=$2
if [[ ! -d "$path" && ! -f "$path" ]]; then echo 'Expected a file or directory' >&2; exit 2; fi
umask 077
tmp=$(mktemp -d) || exit 2
trap 'rm -rf -- "$tmp"' EXIT
trap 'exit 2' HUP TERM INT
printf '%s' "$1" > "$tmp/q" || exit 2
if (( regex )); then
    : > "$tmp/empty"
    "$bin" "$tmp/q" 5 "$tmp/empty" > "$tmp/check" || exit 2
    if [[ -s "$tmp/check" ]]; then cat "$tmp/check" >&2; exit 2; fi
fi
matched=1
runbatch() {
    "$bin" "$tmp/q" "$@" > "$tmp/out" || exit 2
    if [[ -s "$tmp/out" ]]; then
        matched=0
        if (( mode == 3 )); then exit 0; fi
        cat "$tmp/out" || exit 2
    fi
}
if [[ -d "$path" ]]; then
    if (( !recursive )); then echo 'Use -r with a directory' >&2; exit 2; fi
    [[ $path = -* ]] && path="./$path"
    find -P "$path" -type d -samefile "$tmp" -prune -o -type f -print0 > "$tmp/files" || exit 2
    while mapfile -d '' -t -n 64 batch && (( ${#batch[@]} )); do
        printf '%s\0' "${batch[@]}" > "$tmp/names" || exit 2
        runbatch "$((8+mode+regex))" "$tmp/names" "${#batch[@]}" "${batch[@]}"
    done < "$tmp/files"
else
    runbatch "$((mode+regex))" "$path"
fi
exit "$matched"
