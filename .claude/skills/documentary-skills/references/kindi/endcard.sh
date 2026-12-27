# endcard.sh <slug> "<film name>" <t>: subscribe ending of the Short, background from a snapshot of the vertical cut at t
P=/home/user/OpenMontage/projects/$1-doc; cd $P; T=/home/user/RMR-OS/.claude/skills/documentary-skills/templates/short_end
mkdir -p hf-end/assets/fonts snB; cp $T/index.html hf-end/; cp hf-v/assets/fonts/{Amiri-Bold,Amiri-Regular,ArefRuqaa-Bold}.ttf hf-end/assets/fonts/; sed -i "s/>عمر بن الخطاب</>$2</" hf-end/index.html
bash snap.sh hf-v $3 $P/snB; ffmpeg -y -v error -i "$(ls snB/*at-$3s.png)" -vf "gblur=sigma=22,eq=brightness=-0.08" -q:v 2 hf-end/assets/bg.jpg
bash ck.sh hf-end; bash snap.sh hf-end 1.5,3.2,5.5 $P/snE; echo E > end.ready
WORKERS=2 bash render.sh $P hf-end short_end_subscribe.mp4 r3.log; echo OK > end.done
