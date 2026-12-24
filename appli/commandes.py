"""Ce que Gustav0 comprend seul, sans PC ni Internet : heure, date, minuteurs, volume, silence.
Le reste part vers Home Assistant (maison.py), puis plus tard vers GUSTAVE sur un PC."""
import re
import unicodedata

JOURS = "lundi mardi mercredi jeudi vendredi samedi dimanche".split()
MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
UNITES = {m: i for i, m in enumerate(
    "zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize".split())}
UNITES["une"] = 1
DIZAINES = {"vingt": 20, "vingts": 20, "trente": 30, "quarante": 40, "cinquante": 50, "soixante": 60}
MOTS_NOMBRES = sorted({*UNITES, *DIZAINES, "cent", "et", "demi", "demie"})

# Mots donnés à l'oreille pour qu'elle reconnaisse mieux les ordres courants (les noms de la maison s'y ajoutent).
VOCABULAIRE = MOTS_NOMBRES + """gustavo gustave allume allumer éteins éteindre ouvre ouvrir ferme fermer mets mettre règle baisse monte
augmente diminue lance arrête stop pause active désactive coupe annule le la les l' un une des du de d' à au aux dans et sur
toutes tous tout lumière lumières lampe lampes prise prises volet volets chauffage thermostat température musique télé télévision
son volume micro minuteur minuteurs minute minutes seconde secondes heure heures pour cent pourcent degrés rouge bleu vert blanc
jaune orange rose violet salon cuisine chambre bureau entrée couloir garage jardin terrasse salle bain manger maison quelle quel
est il est-il date jour jours sommes nous on aujourd'hui combien temps reste-t-il reste fait-il s'il te plaît merci tais-toi
silence plus moins fort liste courses ajoute note notes lis pause mode tournage fin scène réveil réveille-moi réveille moi demain matin soir semaine quart midi minuit""".split()

# Homophones que le petit modèle d'écoute confond en début d'ordre.
CONFUSIONS = [(r"^(?:mais|mai|met|mes|mettre) (?=un|une|le|la|les|du|de)", "mets "),
              (r"^(?:tint|teint|éteint|éteins|étaient|éteindre|et un) (?=le|la|les|l'|tout)", "éteins "),
              (r"^(?:allumer|allumé|à lumière) ", "allume ")]


def sans_accents(t):
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")


def nettoyer(texte):
    """« gustavo mais un minuteur… » → « mets un minuteur… »"""
    t = re.sub(r"\s+", " ", texte.lower().replace("’", "'")).strip(" .?!,")
    t = re.sub(r"^.*\bgustav[eo]\b[ ,]*", "", t)
    # L'écoute fine d'un PC écrit « 7h30 » et « 5 min » : comme si on l'avait dit en toutes lettres.
    t = re.sub(r"\b(\d+) ?h(?:eures?)? ?(\d{2})?\b", lambda m: "%s heure%s%s" % (m[1], "" if m[1] == "1" else "s", " " + m[2] + (" minutes" if re.search(r"\b(?:minuteur|pause)\b", t) else "") if m[2] else ""), t)
    t = re.sub(r"(?<=\d) ?(min|mn|sec|s)\b\.?", lambda m: " minutes" if m[1][0] == "m" else " secondes", t)
    for a, b in CONFUSIONS:
        t = re.sub(a, b, t)
    return t


def nombre(mots):
    """['vingt', 'cinq'] → 25. None si ce n'est pas un nombre."""
    total = 0
    vu = False
    for m in (x for mot in mots for x in mot.split("-")):
        if m == "et":
            continue
        if m.isdigit():
            total += int(m)
        elif m == "cent" or m == "cents":
            total = max(total, 1) * 100
        elif m in ("vingt", "vingts") and total % 100 == 4:
            total += 76                                     # quatre-vingts
        elif m in DIZAINES:
            total += DIZAINES[m]
        elif m in UNITES:
            total += UNITES[m]
        else:
            return None
        vu = True
    return total if vu else None


_N = r"((?:(?:\d+|%s)[ -]?)+)" % "|".join(sorted((*UNITES, *DIZAINES, "cents", "cent", "et"), key=len, reverse=True))


def duree(t):
    """« une heure et quart », « cinq minutes trente » → secondes (0 si rien)."""
    s = 0
    m = re.search(r"\b" + _N + r"\s*heures?\b(?: et (quart|demie?))?", t)
    if m:
        s += (nombre(m[1].split()) or 0) * 3600 + {"quart": 900, "demi": 1800, "demie": 1800}.get(m[2], 0)
    elif re.search(r"\bdemi[ -]heure", t):
        s += 1800
    m = re.search(r"\b" + _N + r"\s*minutes?\b(?:(?: et)? (demie?)\b| " + _N + r"(?!\s*seconde))?", t)
    if m:
        s += (nombre(m[1].split()) or 0) * 60 + (30 if m[2] else 0) + ((nombre(m[3].split()) or 0) if m[3] else 0)
    m = re.search(r"\b" + _N + r"\s*secondes?\b", t)
    if m:
        s += nombre(m[1].split()) or 0
    return s


def heure(t):
    """« sept heures et demie », « 6 heures 45 », « midi », « huit heures du soir » → (h, m) ou None. t avec accents."""
    m = re.search(r"\bmidi\b|\bminuit\b", t)
    if m:
        h, reste = (12 if m[0] == "midi" else 0), t[m.end():]
        mn = re.match(r" " + _N, reste)
    else:
        m = re.search(r"\b" + _N + r"\s*(?:heures?|h)\b", t)
        if not m:
            return None
        h, reste = nombre(m[1].split()), t[m.end():]
        mn = re.match(r"\s*" + _N, reste)
    minutes = 0
    if re.match(r" et quart", reste):
        minutes = 15
    elif re.match(r" et demie?", reste):
        minutes = 30
    elif re.match(r" moins le quart", reste):
        h, minutes = h - 1, 45
    elif re.match(r" moins " + _N, reste):
        h, minutes = h - 1, 60 - nombre(re.match(r" moins " + _N, reste)[1].split())
    elif mn:
        minutes = nombre(mn[1].split()) or 0
    if re.search(r"\bdu soir\b|\bde l'après-midi\b|\bde l'après midi\b", t) and h < 12:
        h += 12
    return (h % 24, minutes) if 0 <= h <= 24 and 0 <= minutes < 60 else None


def jours(t):
    """Jours répétés d'un réveil, lundi = 0 ; liste vide = une seule fois."""
    if "tous les jours" in t:
        return list(range(7))
    if "en semaine" in t or "la semaine" in t:
        return [0, 1, 2, 3, 4]
    if "week" in t:
        return [5, 6]
    return [i for i, j in enumerate(JOURS) if re.search(r"\b(?:tous les|chaque|les) %ss?\b" % j, t)]


def dire_jours(L):
    L = sorted(L)
    return {(): "", tuple(range(7)): "tous les jours", (0, 1, 2, 3, 4): "en semaine", (5, 6): "le week-end"}.get(tuple(L)) \
        or ("" if not L else "le " + ", le ".join(JOURS[i] for i in L))


def dire_hm(h, m):
    return "%s%s" % ({0: "minuit", 12: "midi"}.get(h, "%d heure%s" % (h, "s" if h > 1 else "")), " %d" % m if m else "")


def nom_minuteur(t):
    """« … dix minutes pour les pâtes », « minuteur pâtes de dix minutes » → « pâtes »"""
    m = re.search(r"\bpour (?:le |la |les |l'|mes |mon |ma )?(.+)$", t) or re.search(r"\bminuteur (?!de |d'|à |une? |\d)([^\d]+?) (?:de|d')\b", t)
    n = m[1].strip() if m else ""
    return "" if not n or duree(n) or nombre(n.split()) is not None else n[:24]


def dire_duree(s):
    s = int(round(s))
    h, m, s = s // 3600, s % 3600 // 60, s % 60
    def u(n, mot):
        return "%s %s%s" % ("une" if n == 1 else n, mot, "s" if n > 1 else "")
    L = [u(n, mot) for n, mot in ((h, "heure"), (m, "minute"), (s, "seconde")) if n]
    return " et ".join([", ".join(L[:-1]), L[-1]] if len(L) > 1 else L) or "zéro seconde"


def dire_heure(d):
    h = {0: "minuit", 12: "midi"}.get(d.hour, "%s heure%s" % ("une" if d.hour == 1 else d.hour, "s" if d.hour > 1 else ""))
    return "Il est %s%s." % (h, " %d" % d.minute if d.minute else "")


def dire_date(d):
    return "Nous sommes le %s %s %s." % (JOURS[d.weekday()], "premier" if d.day == 1 else d.day, MOIS[d.month - 1])


def articles(t):
    """« du lait et des œufs » → ["lait", "œufs"]"""
    L = [re.sub(r"^(?:du |des |de la |de l'|de |d'|le |la |les |l'|un |une )", "", x.strip()) for x in re.split(r",| et ", t)]
    return [x[:60] for x in L if x]


def listes(brut):
    """Courses et notes. brut garde ses accents."""
    m = re.fullmatch(r"(?:ajoute|rajoute|mets|note) (.+?) (?:à|a|sur|dans) (?:la |ma |les )?(?:liste(?: de| des)? courses?|liste|courses)", brut)
    if m:
        return "courses_ajouter", articles(m[1])
    m = re.fullmatch(r"(?:enlève|retire|supprime|raye|barre) (.+?) (?:de|à|a|sur|dans) (?:la |ma |les )?(?:liste(?: de| des)? courses?|liste|courses)", brut)
    if m:
        return "courses_oter", articles(m[1])
    if re.search(r"\bliste\b|\bcourses\b", brut):
        if re.match(r"(?:vide|efface|supprime)\b", brut):
            return "courses_vider", None
        if re.match(r"(?:qu'est|que|quoi|lis|dis|donne|il y a quoi|c'est quoi|la liste)", brut):
            return "courses_lire", None
    if re.fullmatch(r"(?:lis|dis|donne|relis)(?: moi)? (?:mes|les) notes", brut):
        return "notes_lire", None
    m = re.fullmatch(r"(?:note|prends? (?:en )?note|prends? une note)(?: que| de| qu'| d')? ?(.+)", brut)
    if m:
        return "note", m[1][:300]
    return None


def comprendre(texte, d):
    """Texte nettoyé → (action, valeur) ou None si ce n'est pas pour Gustav0 seul. d = maintenant."""
    t = sans_accents(texte).replace("-", " ")
    brut = texte.replace("-", " ")
    if re.fullmatch(r"(?:stop|arrete(?: toi)?|tais toi|silence|chut|laisse tomber|rien|merci)(?: gustav[eo])?", t):
        return "silence", None
    if re.fullmatch(r"(?:on reprend|reprise|(?:fin|arrete|termine|stop)(?: de)?(?: la)? pause|(?:fin|quitte|arrete|termine)(?: du| le)?(?: mode)? (?:tournage|plateau|regie))", t):
        return "plateau_fin", None
    m = re.fullmatch(r"(?:mode pause|(?:lance |fais |on fait )?(?:une |la )?pause)(?: (?:de |d')?(.+))?", brut)
    if m and t != "pause" and (not m[1] or duree(m[1])):        # « pause » tout court, c'est la musique
        return "pause", duree(m[1]) if m[1] else 900
    if re.fullmatch(r"(?:passe en |lance (?:le )?|active (?:le )?)?mode (?:tournage|plateau|regie)", t):
        return "tournage", None
    a = listes(brut)
    if a:
        return a
    if re.search(r"\bminuteurs?\b|\bcompte a rebours\b", t):
        if re.search(r"\b(?:arrete|annule|stop|coupe|supprime|enleve)", t):
            return "minuteur_annuler", None
        if re.search(r"\b(?:combien|reste)\b", t):
            return "minuteur_reste", None
        s = duree(re.sub(r"\bpour (?!\S*(?:%s)).*$" % "|".join(MOTS_NOMBRES), "", brut) or brut)
        return ("minuteur", (s, nom_minuteur(brut))) if s else ("dire", "Un minuteur de combien de temps ?")
    if re.search(r"\breveils?\b|\breveille[ -]moi\b", t):
        if re.search(r"\b(?:annule|supprime|enleve|coupe|desactive|arrete)", t):
            return "reveil_annuler", None
        h = heure(brut)
        if h:
            return "reveil", (h, jours(t))
        if re.search(r"\b(?:quelle?|quand|combien)\b", t):
            return "reveil_quand", None
        return "dire", "À quelle heure ?"
    if re.search(r"\bquelle heures?\b|\bheure est il\b|^l'heure$", t):
        return "dire", dire_heure(d)
    if re.search(r"\bquel jours?\b|\bquelle (?:est la )?date\b|\bon est le combien\b", t):
        return "dire", dire_date(d)
    if re.match(r"(?:le )?(?:son|volume) a ", t):
        t, brut = "mets " + t, "mets " + brut
    # « baisse le son de la télé » est pour la maison, « baisse le son » pour Gustav0.
    m = re.fullmatch(r"(monte|augmente|baisse|diminue|mets|regle) (?:un peu )?(?:le )?(?:son|volume)(?: (?:a|de) (.+?)(?: ?(?:%|pourcent|pour cent))?)?", t)
    if m:
        n = nombre(re.sub(r"^.* (?:à|a|de) ", "", brut).replace("pour cent", "").replace("pourcent", "").replace("%", "").split()) if m[2] else None
        if m[2] and n is None:
            return None
        if n is not None and m[1] in ("mets", "regle") or n is not None and " a " in t:
            return "volume", max(0, min(100, n))
        if m[1] in ("mets", "regle"):
            return None
        return "volume_relatif", (n or 15) * (-1 if m[1] in ("baisse", "diminue") else 1)
    if re.fullmatch(r"(?:plus|moins) fort|parle (?:plus|moins) fort", t):
        return "volume_relatif", 15 if "plus" in t else -15
    if re.fullmatch(r"(?:coupe|desactive|arrete|eteins) (?:le|ton) micro", t):
        return "micro_couper", None
    if re.search(r"\b(?:qui es tu|t'es qui|comment tu t'appelles)\b", t):
        return "dire", "Je suis Gustave, l'assistant de Gustav0. Je m'occupe de la maison, de l'heure et des minuteurs."
    return None
