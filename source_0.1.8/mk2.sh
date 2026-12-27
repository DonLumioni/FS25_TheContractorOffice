set -e
bash mk.sh > /dev/null
rm -rf new3; cp -r ../conv6 new3; python3 pool.py /home/user/donlumioni/fs25_thecontractoroffice new3
cp new2/i3d/tableBoardroomSet.i3d new3/i3d/; cp new2/xml/tableBoardroomSet.xml new3/xml/
python3 lockers.py /home/user/donlumioni/fs25_thecontractoroffice new3
