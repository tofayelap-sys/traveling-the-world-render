L={
"Illustrative: alligator":"caiman8","Illustrative: crocodile":"39018596 caiman4","Illustrative: gharial":"croc8","Illustrative: crocodiles in a zoo":"caiman10",
"Giant otters (filmed in a zoo)":"px251835",
"Illustrative: sea otters":"2554522 otter5 px3342 otter10 otter1",
"Illustrative: another otter species":"34945109 34945108 34945107 px301139 px306490 34945110",
"Illustrative: another species":"otter6 px65595 otter20",
"Illustrative: gray wolf":"wolves11","Illustrative: leopard":"cat1 cat5 cat3",
"Illustrative: ferret, same family":"weasel7","Illustrative: young alligator":"caiman2",
"Illustrative: another river":"oxbowlake4 jriver4 jriver7 oxbowlake7 riverbank9 32740676 9480802 canoerive4 canoerive14 canoerive5 canoerive13 12355433 31320313 30560885",
"Illustrative: actors":"7787008 binocular19 hunter16 binocular4 aboat11",
"Illustrative":"soundreco12 34645273 4985367 29853742 mink1 animalfur4 furcoat7 6981523 oldphotos2 7610863 7610854 10354557 furcoat3 gate5 trap1 cam4 zoo2 goldminin1 wildfire14 30081634",
"Piranhas":"px156143","River in Brazil":"27731504","Brasília":"bras1"}
open('amz017/labels.tsv','w').write(''.join(f'{k}\t{v}\n' for v,ks in L.items() for k in ks.split()))
B={
"water":"otter20 caiman8 39018596 oxbowlake4 34945108 croc8 otter6 px65595 jriver7 9480802 canoerive4 canoerive14 canoerive13 aboat11 goldminin1 riverbank9",
"calm":"2554522 otter1 otter10 otter5 px251835 px3342 jriver4 12355433 31320313 30560885 caiman10 px306490 34945109 34945110",
"underwater":"27731504 px156143","aerial_water":"oxbowlake7 32740676 canoerive5 30081634",
"forest":"wolves11 cat1 weasel7 cat5 px301139 cat3 34945107 binocular19 binocular4 hunter16 caiman2",
"quiet":"furcoat3 7787008 10354557 soundreco12 34645273 4985367 29853742 mink1 animalfur4 6981523 oldphotos2 7610863 7610854 trap1",
"night":"caiman4","wind":"furcoat7 cam4 gate5 bras1","market":"zoo2","fire":"wildfire14"}
open('amz017/beds.txt','w').write(''.join(f'{c} {k}\n' for c,k in B.items()))
s=set(l.split()[1] for l in open('amz017/slots.txt')); a=set(' '.join(L.values()).split()); b=set(' '.join(B.values()).split())
print('nolabel',s-a,'nobed',s-b,'extra',(a|b)-s)
