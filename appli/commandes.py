"""Ce que Gustavo comprend seul, sans PC ni Internet : heure, date, minuteurs, volume, silence.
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
silence plus moins fort scène""".split()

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


def comprendre(texte, d):
    """Texte nettoyé → (action, valeur) ou None si ce n'est pas pour Gustavo seul. d = maintenant."""
    t = sans_accents(texte).replace("-", " ")
    brut = texte.replace("-", " ")
    if re.fullmatch(r"(?:stop|arrete(?: toi)?|tais toi|silence|chut|laisse tomber|rien|merci)(?: gustav[eo])?", t):
        return "silence", None
    if re.search(r"\bminuteurs?\b|\bcompte a rebours\b", t):
        if re.search(r"\b(?:arrete|annule|stop|coupe|supprime|enleve)", t):
            return "minuteur_annuler", None
        if re.search(r"\b(?:combien|reste)\b", t):
            return "minuteur_reste", None
        s = duree(brut)
        return ("minuteur", s) if s else ("dire", "Un minuteur de combien de temps ?")
    if re.search(r"\bquelle heures?\b|\bheure est il\b|^l'heure$", t):
        return "dire", dire_heure(d)
    if re.search(r"\bquel jours?\b|\bquelle (?:est la )?date\b|\bon est le combien\b", t):
        return "dire", dire_date(d)
    # « baisse le son de la télé » est pour la maison, « baisse le son » pour Gustavo.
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
        return "dire", "Je suis Gustave, l'assistant de Gustavo. Je m'occupe de la maison, de l'heure et des minuteurs."
    return None
