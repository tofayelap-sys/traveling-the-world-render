# per episode: {line: [(text in script, spoken text, ipa or None)]}
G={}
cai=[('caimans','caimans',None),('caiman','caiman',None)]  # the dictionary reading KAY-mun is already right
cap=[('capybaras','capybaras',None)]
G[2]={p:[] for p in 'P001 P006 P015 P018 P020 P021 P023 P024 P026 P027 P029 P033 P034 P037 P045 P047'.split()}
G[2]['P018']=[('Cuiabá','cuiaba','kˌuːjəbˈɑː')]
G[2]['P021']=[('1970s','nineteen seventies',None)]
G[2]['P029']=[('1960s','nineteen sixties',None)]
G[2]['P034']=[('Pantanal','pantanal','pˌæntənˈɑːl')]
G[3]={'P008':[('yaguareté','yaguarete','jˌɑːɡwɑːɹətˈeɪ')],'P048':[('IUCN','I U C N','ˌaɪjˌuːsˌiːˈɛn'),('Guilherme','guilherme','ɡiljˈɛɹmi'),('Alvarenga','alvarenga','ˌælvəɹˈɛŋɡə')],'P049':[('IUCN','I U C N','ˌaɪjˌuːsˌiːˈɛn')]}
eun=('Eunectes','eunectes','juːnˈɛktiːz')
G[4]={'P011':[('Orinoco','orinoco','ˌɔːɹɪnˈoʊkoʊ')],'P034':[eun,('akayima','akayima','ˌɑːkəjˈiːmə'),('murinus','murinus','mjʊɹˈaɪnəs')],'P047':[('parthenogenesis','parthenogenesis','pˌɑːɹθənoʊdʒˈɛnəsɪs')]}
G[5]={'P005':[('Melanosuchus niger','melanosuchus niger','mˌɛlənoʊsˈuːkəs nˈaɪdʒɚ')],'P016':[('várzea','varzea','vˈɑːɹziə'),('Negro','negro','nˈeɪɡɹoʊ')],'P019':[('tapetum lucidum','tapetum lucidum','təpˈiːɾəm lˈuːsɪdəm')],'P037':[('Coatis','coatis','koʊˈɑːɾiz'),('tegu','tegu','tˈɛɡuː')]}
G[6]={'P019':[('Mato Grosso','mato grosso','mˌɑːtuː ɡɹˈoʊsuː'),('capuchins','capuchins','kˈæpjʊtʃˌɪnz')],'P021':[('coatis','coatis','koʊˈɑːɾiz'),('iguanas','iguanas','ɪɡwˈɑːnəz')],'P024':[('kapok','kapok','kˈeɪpɑːk')]}
lac=('Lachesis','lachesis','lˈækəsɪs'); ag=[('agoutis','agoutis','əɡˈuːɾiz'),('agouti','agouti','əɡˈuːɾi')]
G[7]={'P004':[lac,('muta','muta','mjˈuːɾə')],'P005':[('Linnaeus','linnaeus','lɪnˈiːəs')],'P007':[('Surucucu','surucucu','sˌuːɹuːkuːkˈuː'),('Shushupe','shushupe','ʃuːʃˈuːpeɪ'),('mapepire zanana','mapepire zanana','mˌɑːpəpˈɪɹi zənˈɑːnə')],'P012':[('Guianas','guianas','ɡiˈɑːnəz')],'P014':ag,'P019':ag,'P038':ag,'P047':[('IUCN','I U C N','ˌaɪjˌuːsˌiːˈɛn')]}
phy=('Phyllobates','phyllobates','fˌɪloʊbˈeɪtiːz'); bt='bətɹˌækətˈɑːksɪn'
G[8]={'P004':[('Dendrobatidae','dendrobatidae','dˌɛndɹoʊbˈæɾɪdˌiː')],'P008':[('aposematic','aposematic','ˌæpəsəmˈæɾɪk')],'P012':[phy,('terribilis','terribilis','təɹˈɪbəlɪs')],'P014':[('Batrachotoxin','batrachotoxin',bt)],'P025':[('Emberá','embera','ˌɛmbəɹˈɑː')],'P027':[phy],'P036':[('bromeliad','bromeliad','bɹoʊmˈiːliˌæd')],'P040':[('Ranitomeya imitator','ranitomeya imitator','ɹˌænɪtoʊmˈeɪə ˈɪmɪtˌeɪɾɚ')],'P047':[('Erythrolamprus epinephalus','erythrolamprus epinephalus','ɪɹˌɪθɹoʊlˈæmpɹəs ˌɛpɪnˈɛfələs'),('batrachotoxin','batrachotoxin',bt)],'P050':[('Epipedobates tricolor','epipedobates tricolor','ˌɛpɪpˌɛdoʊbˈeɪtiːz tɹˈaɪkˌʌlɚ'),('epibatidine','epibatidine','ˌɛpɪbˈæɾɪdˌiːn')]}
lon=('Lonomia','lonomia','loʊnˈoʊmiə')
G[9]={'P006':[('bivouac','bivouac','bˈɪvuːˌæk')],'P009':[('Dermatobia hominis','dermatobia hominis','dˌɜːmətˈoʊbiə hˈɑːmɪnɪs')],'P013':[lon],'P015':[lon,('obliqua','obliqua','əblˈiːkwə')],'P019':[('apiary','apiary','ˈeɪpiˌɛɹi'),('Paulo','paulo','pˈaʊloʊ')],'P024':[('Leishmania','leishmania','liːʃmˈeɪniə'),('leishmaniasis','leishmaniasis','lˌiːʃmənˈaɪəsɪs')],'P027':[('Paraponera clavata','paraponera clavata','pˌæɹəpənˈɛɹə kləvˈɑːɾə')],'P031':[('Sateré-Mawé','satere mawe','sˌɑːtəɹˈeɪ mɑːwˈeɪ')],'P034':[('Trypanosoma cruzi','trypanosoma cruzi','tɹˌɪpənəsˈoʊmə kɹˈuːzi')],'P036':[('Barcarena','barcarena','bˌɑːɹkəɹˈeɪnə'),('Pará','para','pəɹˈɑː'),('açaí','acai','ˌɑːsaɪˈiː')],'P039':[('Anopheles darlingi','anopheles darlingi','ənˈɑːfəlˌiːz dɑːɹlˈɪndʒi')]}
