for i in "$@"; do o=assets/photos/$i.jpg; [ -s $o ] || curl -s --fail --retry 12 --retry-max-time 200 -o $o "$(awk -F'\t' -v i=$i '$1==i{print $3;exit}' artifacts/ph_seen.tsv)"; done; echo ALLDONE
