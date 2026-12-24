"""Micro (arecord), écoute (Vosk), parole (Piper), lecture (aplay). Tout reste dans le boîtier."""
import collections
import json
import re
import subprocess
import threading
import time

import numpy as np

TAUX = 16000
NOMS = {"gustavo", "gustave"}                               # l'appareil et son IA : il répond aux deux
BLOC = 1600                                                 # 0,1 s


def cartes(commande):
    """Cartes son vues par arecord/aplay → [(identifiant, nom lisible)]"""
    try:
        s = subprocess.run([commande, "-l"], capture_output=True, text=True, timeout=5).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    vues = {}
    for m in re.finditer(r"^\S+ \d+\s?: (\S+) \[(.+?)\]", s, re.M):
        vues.setdefault(m[1], m[2])
    return list(vues.items())


def choisir(voulue, L):
    """La carte choisie si elle est branchée, sinon la première en USB, sinon la première."""
    ids = [i for i, _ in L]
    if voulue in ids:
        return voulue
    return next((i for i in ids if not re.match(r"vc4|bcm|Headphones", i)), ids[0] if ids else None)


class Micro:
    """Donne des blocs de 0,1 s ; se rebranche seul si le micro est retiré puis remis."""

    def __init__(self, config, signaler=lambda present: None):
        self.c, self.signaler = config, signaler
        self.p, self.niveau = None, 0                       # niveau : 0 à 100, pour la jauge de la page web

    def relancer(self):
        if self.p:
            self.p.kill()

    def __iter__(self):
        while True:
            carte = choisir(self.c["micro"], cartes("arecord"))
            if carte:
                self.p = subprocess.Popen(["arecord", "-q", "-D", "plughw:CARD=" + carte, "-f", "S16_LE", "-r", str(TAUX),
                                           "-c", "1", "-t", "raw"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
                bon = False
                while len(b := self.p.stdout.read(BLOC * 2)) == BLOC * 2:
                    if not bon:
                        bon = True
                        self.signaler(True)
                    self.niveau = int(100 * min(1, np.abs(np.frombuffer(b, np.int16).astype(np.int32)).max() / 20000) ** .5)
                    yield b
                self.niveau = 0
                self.p.kill()
                self.p.wait()
            self.signaler(False)
            time.sleep(2)


class Oreille:
    """Écoute en continu ; « Gustavo » ou « Gustave » dans une phrase la rend intéressante. Un seul fil l'utilise.
    L'écoute est libre (elle se trompe rarement de mot) ; le vocabulaire de la maison ne sert qu'en deuxième essai."""
    ATTENTE, MAXI = 6, 12                                   # secondes de silence tolérées, durée maxi d'un ordre

    def __init__(self, dossier):
        import vosk
        vosk.SetLogLevel(-1)
        self.vosk = vosk
        self.m = vosk.Model(dossier)
        self.mots = []
        self.fond, self.calme = 100.0, 0                    # bruit de fond de la pièce, blocs calmes d'affilée
        self.oublier()

    def apprendre(self, phrases):
        """Vocabulaire connu du modèle ; un nom dont un mot est inconnu est ignoré."""
        self.mots = sorted({p.lower() for p in phrases
                            if p and all(self.m.vosk_model_find_word(x) >= 0 for x in p.lower().split())})

    def oublier(self):
        self.r = self.vosk.KaldiRecognizer(self.m, TAUX)
        self.passe = collections.deque(maxlen=20)           # 2 s gardées pour le deuxième essai
        self.fin = None                                     # phrase déjà terminée au moment du réveil
        self.son = []

    def _lire(self, bloc):
        """→ (texte de la phrase en cours, phrase terminée ?)"""
        if self.r.AcceptWaveform(bloc):
            return json.loads(self.r.Result())["text"], True
        return json.loads(self.r.PartialResult())["partial"], False

    def reveil(self, bloc):
        self.passe.append(bloc)
        # Pièce silencieuse depuis 1,5 s : on n'analyse plus, le Pi reste froid. Au premier bruit, on reprend 0,4 s avant.
        force = float(np.sqrt((np.frombuffer(bloc, np.int16).astype(np.float32) ** 2).mean()))
        bruit = force > max(30, 1.8 * self.fond)
        self.fond += (force - self.fond) * (.2 if force < self.fond else .005)
        dormait, self.calme = self.calme >= 15, 0 if bruit else self.calme + 1
        if self.calme >= 15:
            return False
        if dormait:
            bloc = b"".join(list(self.passe)[-4:])
        t, fini = self._lire(bloc)
        if not NOMS & set(t.split()):
            return False
        self.fin = t if fini else None
        return True

    def ordre(self, blocs, direct=lambda t: None, continuer=lambda: True, touche=False):
        """Écoute jusqu'à la fin de la phrase → textes possibles, du plus sûr au moins sûr ([] si rien n'a été dit)."""
        if touche:
            self.oublier()
        nomme, garde, n, dernier = touche, list(self.passe), 0, ""
        self.son = garde                                    # la phrase entière, pour l'écoute fine d'un PC (cerveau.py)
        suite = lambda t: re.sub(r"^.*\bgustav[eo]\b ?", "", t)
        t, fini = self.fin or "", bool(self.fin)
        while True:
            if fini:
                if not nomme and not NOMS & set(t.split()):
                    return []                               # la fin de la phrase a montré que ce n'était pas « Gustavo »
                nomme = True
                if suite(t):
                    return [t] + self._deuxieme(b"".join(garde), t)
            if suite(t) and suite(t) != dernier:
                dernier = suite(t)
                direct(dernier)
            b = next(blocs, None)
            if b is None or n > self.MAXI * 10:
                t = json.loads(self.r.FinalResult())["text"]
                return [t] if suite(t) and (nomme or NOMS & set(t.split())) else []
            if not continuer() or not dernier and n > self.ATTENTE * 10:
                return []
            n += 1
            garde.append(b)
            t, fini = self._lire(b)

    def entendre(self, blocs, secondes):
        """Texte entendu pendant ce temps (pour arrêter un réveil à la voix)."""
        self.oublier()
        t = ""
        while True:                                         # blocs enregistrés pendant la sonnerie : arrivent d'un coup, à jeter
            debut = time.monotonic()
            if next(blocs, None) is None:
                return t
            if time.monotonic() - debut > .04:
                break
        for _ in range(int(secondes * 10)):
            b = next(blocs, None)
            if b is None:
                break
            x, fini = self._lire(b)
            if fini:
                t += " " + x
        return (t + " " + json.loads(self.r.FinalResult())["text"]).strip()

    def _deuxieme(self, son, premier):
        """Essai paresseux avec le vocabulaire de la maison : calculé seulement si le premier texte n'a pas été compris."""
        def essai():
            r = self.vosk.KaldiRecognizer(self.m, TAUX, json.dumps(self.mots + ["[unk]"], ensure_ascii=False))
            r.AcceptWaveform(son)
            t = json.loads(r.FinalResult())["text"]
            return "" if "[unk]" in re.sub(r"^.*\bgustav[eo]\b", "", t) or t == premier else t
        return [essai] if self.mots else []


class Bouche:
    def __init__(self, fichier, config):
        from piper_tts import PiperVoice
        self.v = PiperVoice.load(fichier)
        self.c = config
        self.p = None
        self.verrou = threading.Lock()
        self.coupee = threading.Event()

    def synthese(self, texte):
        """→ (échantillons int16 mono, fréquence)"""
        from piper_tts import SynthesisConfig
        texte = texte.replace("Gustav0", "Gustavo")          # s'écrit avec un zéro, se dit avec un o
        L = list(self.v.synthesize(texte, SynthesisConfig(length_scale=100 / self.c["vitesse"])))
        return (np.concatenate([c.audio_int16_array for c in L]), L[0].sample_rate) if L else (np.zeros(1, np.int16), 22050)

    @staticmethod
    def enveloppe(a, taux, pas=.05):
        """Ouverture de la bouche, 20 valeurs par seconde, de 0 à 1."""
        n = int(taux * pas)
        b = np.pad(a.astype(np.float32), (0, -len(a) % n)).reshape(-1, n)
        e = np.sqrt((b ** 2).mean(1))
        return [round(float(x), 2) for x in np.clip(e / max(1.0, np.percentile(e, 95)), 0, 1)]

    def jouer(self, a, taux, volume=None):
        carte = choisir(self.c["enceinte"], cartes("aplay"))
        if not carte or self.coupee.is_set():
            return False
        # Volume réglé ici : il marche pareil sur toutes les enceintes. Courbe au carré, plus naturelle à l'oreille.
        a = (a * ((self.c["volume"] if volume is None else volume) / 100) ** 2).astype(np.int16)
        with self.verrou:
            self.p = subprocess.Popen(["aplay", "-q", "-D", "sysdefault:CARD=" + carte, "-f", "S16_LE", "-r", str(taux),
                                       "-c", "1", "-t", "raw"], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
            try:
                self.p.communicate(a.tobytes())
            except OSError:
                pass
            return self.p.returncode == 0

    def couper(self):
        self.coupee.set()
        if self.p and self.p.poll() is None:
            self.p.kill()


def note(frequences, duree=.09, taux=22050):
    """Le timbre de Gustav0 : une lame de bois frappée doucement. Chaque note résonne sous la suivante."""
    pas, queue = int(taux * duree), int(taux * .5)
    a = np.zeros(pas * len(frequences) + queue)
    t = np.arange(queue) / taux
    for i, f in enumerate(frequences):
        if f:
            a[i * pas:i * pas + queue] += (np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + .22 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 38)) \
                * np.minimum(1, t / .004) * np.minimum(1, (queue - np.arange(queue)) / 600)
    return (a / max(1, np.abs(a).max()) * 11000).astype(np.int16), taux
