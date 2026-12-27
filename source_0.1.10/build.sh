# Builds the office from 0.1.9.4 and converts the new models. TEXT keeps the text versions for the preview.
set -e
cd /home/user/w/bd; rm -rf office text; cp -r ../cw/office office
python3 boards.py /home/user/donlumioni/fs25_thecontractoroffice office
mkdir text; cp office/i3d/{officeScreenText,officeHandText,suppliesScreen,storesScreen,jobBoard,computerDesk,financeDesk,officeLetters,tractorDisplay,trophies}.i3d text/
(cd ../cv && for k in officeScreenText officeHandText "suppliesScreen storesScreen jobBoard" computerDesk financeDesk tractorDisplay officeLetters trophies; do bash conv.sh ../bd/office $k & done; wait)
