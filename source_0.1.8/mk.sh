set -e
R=/home/user/donlumioni/fs25_thecontractoroffice; rm -rf new2; cp -r ../conv5 new2
for f in signs screen table; do python3 $f.py $R new2; done
