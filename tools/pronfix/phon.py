import re
def build(tok,text,rules):
    """phonemize text; every rule's words are cut out and their exact IPA put in, so nothing depends on respelling"""
    parts=[text]; 
    t=text; slots={}
    for i,(a,sp,ipa) in enumerate(rules):
        if ipa is None: t=re.sub(r'(?<!\w)'+re.escape(a)+r'(?!\w)',sp,t); continue
        # carrier word with a unique, stable reading
        car=['zorvex','quimbol','trastig','plindor'][len(slots)]
        t,n=re.subn(r'(?<!\w)'+re.escape(a)+r'(?!\w)',car,t)
        if n: slots[car]=ipa
    ph=tok.phonemize(t,'en-us')
    assert slots or any(sp in t for a,sp,i in rules if i is None) or not rules,(text,rules)
    for car,ipa in slots.items():
        c=tok.phonemize(car,'en-us'); assert c in ph,(car,c,ph); ph=ph.replace(c,ipa)
    return ph
