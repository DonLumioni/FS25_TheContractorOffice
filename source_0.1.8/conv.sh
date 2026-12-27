# conv.sh <mod folder> <name>...  runs GIANTS' converter on text i3d files
D=$(realpath $1); shift; cd /home/user/w/cv
for k in "$@"; do env -i PATH=/usr/bin:/bin HOME=$PWD WINEPREFIX=$PWD/pfx WINEDEBUG=-all timeout 60 /usr/lib/wine/wine64 i3dConverter.exe -in "Z:$D/i3d/$k.i3d" -out "Z:$D/i3d/$k.i3d" -gamePath "Z:/home/user/w/cv/game/" > log_$k.txt 2>&1; echo "$k exit $? shapes $(stat -c %s $D/i3d/$k.i3d.shapes 2>/dev/null)"; done
