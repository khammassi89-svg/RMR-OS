# newproj.sh <slug>: project folder with every script and folder mkfilm.py, scn.py and chain.sh expect
S=/home/user/RMR-OS/.claude/skills/documentary-skills; B=/home/user/OpenMontage/projects; P=$B/$1-doc
mkdir -p $P/{raw/tts,ref,artifacts/{quran,publish},renders,assets/{sfx,hf_images,pixabay,freepik,photos,stills},hf/{compositions,assets/{audio,video,map,amb,fonts}},hf-v/compositions} $B/jabir-doc
cp -n $S/scripts/*.py $S/scripts/*.sh $P/; cp $S/references/bukhari/{chain.sh,ck.sh,enc.sh,lens.py,sheet.py,sil.py,trim.py,make_dive.py,make_map.py} $P/; cp $S/references/jabir/prep.py $B/jabir-doc/
cp $S/references/kindi/build.py $P/ref/build.py; cp $S/scripts/tactics.py $P/ref/tactics.py; cp $S/templates/fonts/* $P/hf/assets/fonts/
cp $S/scripts/{q61,pq,autopost,post,sheets}.sh $S/scripts/times.py $B/
[ -f $P/artifacts/freepik.tsv ] || printf 'name\tid\tuser\ttitle\turl\n' > $P/artifacts/freepik.tsv
[ -f $P/artifacts/pixabay_photos.tsv ] || printf 'id\tuser\turl\n' > $P/artifacts/pixabay_photos.tsv
