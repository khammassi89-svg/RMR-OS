# one clip at a time; curl waits as long as the server's Retry-After asks
for i in "$@"; do o=assets/pixabay/$i.mp4; [ -s $o ] && continue
 u=$(awk -F'\t' -v i=$i '$2==i{print $6;exit}' artifacts/seen.tsv)
 curl -s --fail --retry 12 --retry-max-time 300 -o $o.part "$u" && mv $o.part $o; echo $i $?; done; echo ALLDONE
