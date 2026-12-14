"""Configurazione: canali, parole chiave e fonti. Modifica liberamente."""
from urllib.parse import quote_plus

CATEGORY = "🛡️ POLIZIA VALUTARIA"

# chiave -> canale, descrizione, colore embed, parole chiave per la classificazione
TOPICS = {
    "ultime-ore": dict(channel="🚨-ultime-ore", color=0xE74C3C,
        desc="Flash: arresti, sequestri e operazioni delle ultime ore (tutti i temi).",
        keywords=[]),
    "riciclaggio": dict(channel="🧼-riciclaggio", color=0x3498DB,
        desc="Riciclaggio, autoriciclaggio, antiriciclaggio, segnalazioni sospette.",
        keywords=["riciclaggio", "autoriciclaggio", "antiriciclaggio", "money laundering", "aml",
                  "reimpiego", "uif", "segnalazioni sospette", "prestanome", "hawala",
                  "capitali illeciti", "schermatura"]),
    "cripto": dict(channel="🪙-cripto", color=0xF1C40F,
        desc="Criptovalute, exchange, wallet, blockchain e crimini finanziari digitali.",
        keywords=["cripto", "crypto", "bitcoin", "blockchain", "token", "exchange", "wallet",
                  "nft", "stablecoin", "defi", "ransomware", "mica "]),
    "evasione-frodi": dict(channel="🧾-evasione-frodi-fiscali", color=0x9B59B6,
        desc="Evasione, fatture false, frodi IVA, crediti d'imposta, esterovestizione.",
        keywords=["evasione", "frode fiscale", "fatture false", "operazioni inesistenti", "iva",
                  "carosello", "paradisi fiscali", "cartiere", "crediti d'imposta", "superbonus",
                  "esterovestizione", "transfer pricing", "dichiarazione infedele", "omessa dichiarazione",
                  "bancarotta", "reati tributari"]),
    "carburanti": dict(channel="⛽-carburanti-accise", color=0xE67E22,
        desc="Frodi sui carburanti, accise, depositi fiscali, controlli ai distributori.",
        keywords=["carburant", "gasolio", "benzina", "accise", "accisa", "deposito fiscale",
                  "depositi commerciali", "distributori", "oli minerali", "petrolifer", "lubrificant"]),
    "contrabbando": dict(channel="🛃-contrabbando-dogane", color=0x1ABC9C,
        desc="Contrabbando, dogane, tabacchi, contraffazione.",
        keywords=["contrabbando", "dogana", "dogane", "sigarette", "tabacchi", "contraffa",
                  "diritti di confine", "merce illecita", "customs"]),
    "valuta-contante": dict(channel="💶-valuta-contante", color=0x2ECC71,
        desc="Controlli valutari, trasporto di contante, movimentazioni sospette, oro.",
        keywords=["contante", "valuta", "trasporto di denaro", "denaro contante", "controlli valutari",
                  "movimentazione", "oro da investimento", "cash", "banconote", "money transfer"]),
    "fondi-ue": dict(channel="🇪🇺-fondi-ue-pnrr", color=0x2980B9,
        desc="Frodi su PNRR e fondi europei, Procura Europea (EPPO).",
        keywords=["pnrr", "fondi europei", "fondi ue", "procura europea", "eppo", "frodi comunitarie",
                  "contributi", "sovvenzioni", "truffa aggravata"]),
    "gioco-illegale": dict(channel="🎰-gioco-illegale", color=0xC0392B,
        desc="Scommesse e gioco d'azzardo illegali, slot, piattaforme abusive.",
        keywords=["scommesse", "gioco d'azzardo", "gioco illegale", "slot", "betting", "giochi e scommesse",
                  "gambling"]),
    "usura-abusivismo": dict(channel="🦈-usura-abusivismo", color=0x7F8C8D,
        desc="Usura, abusivismo finanziario e creditizio, estorsioni.",
        keywords=["usura", "abusivismo", "mediazione creditizia", "estorsione", "cessione del quinto",
                  "prestiti abusivi"]),
    "internazionale": dict(channel="🌍-internazionale", color=0x34495E,
        desc="FATF/GAFI, Europol, FinCEN, AMLA, sanzioni: cosa succede nel mondo.",
        keywords=["fatf", "gafi", "europol", "fincen", "egmont", "amla", "ofac", "interpol", "sanctions",
                  "sanzioni", "offshore", "money laundering"]),
    "normativa": dict(channel="📚-normativa-circolari", color=0x8E44AD,
        desc="Leggi, decreti, circolari, sentenze rilevanti per il lavoro della GdF.",
        keywords=["circolare", "decreto", "normativa", "direttiva", "regolamento", "cassazione",
                  "sentenza", "d.lgs", "legge di bilancio"]),
    "approfondimenti": dict(channel="🎓-approfondimenti", color=0x16A085,
        desc="Per imparare: articoli di analisi, inchieste e la Lezione del giorno.",
        keywords=[]),
}

# Termini che identificano il perimetro Guardia di Finanza / Polizia Valutaria
CORE = ["guardia di finanza", "fiamme gialle", "gdf", "g.d.f", "polizia valutaria", "nspv",
        "scico", "gico", "nucleo speciale", "finanzieri"]

# Parole che fanno scattare anche la copia nel canale #ultime-ore
BREAKING = ["arrest", "sequestr", "perquisizion", "operazione", "blitz", "fermat", "indagat",
            "misura cautelare", "confisc", "seized", "arrested", "raid"]

GN = "https://news.google.com/rss/search?q={q}&hl={hl}&gl={gl}&ceid={ceid}"


def gnews(query: str, lang: str = "it", days: int = 3) -> str:
    hl, gl, ceid = ("it", "IT", "IT:it") if lang == "it" else ("en-US", "US", "US:en")
    return GN.format(q=quote_plus(f"{query} when:{days}d"), hl=hl, gl=gl, ceid=ceid)


def _q(name, query, hint=None, lang="it", force=False, edu=False, days=3):
    return dict(name=name, url=gnews(query, lang, days), hint=hint, strict=False,
                force=force, educational=edu)


GDF = '"Guardia di Finanza"'
SOURCES = [
    # --- Google News (aggrega centinaia di testate: ANSA, Adnkronos, Reuters, Sole 24 Ore, locali...) ---
    _q("GN riciclaggio", f'{GDF} riciclaggio', "riciclaggio"),
    _q("GN polizia valutaria", '"polizia valutaria" OR "nucleo speciale polizia valutaria"', "riciclaggio"),
    _q("GN antiriciclaggio", 'antiriciclaggio UIF "segnalazioni sospette"', "riciclaggio"),
    _q("GN cripto", f'{GDF} (cripto OR criptovalute OR bitcoin OR blockchain)', "cripto"),
    _q("GN evasione", f'{GDF} (evasione OR "frode fiscale" OR "fatture false" OR "crediti d\'imposta")', "evasione-frodi"),
    _q("GN carburanti", f'{GDF} (carburanti OR accise OR gasolio OR "depositi fiscali")', "carburanti"),
    _q("GN contrabbando", f'{GDF} (contrabbando OR dogane OR sigarette OR contraffazione)', "contrabbando"),
    _q("GN valuta", f'{GDF} (contante OR valuta OR "trasporto di denaro")', "valuta-contante"),
    _q("GN fondi UE", f'{GDF} (PNRR OR "fondi europei" OR "Procura europea")', "fondi-ue"),
    _q("GN gioco", f'{GDF} (scommesse OR "gioco illegale" OR slot)', "gioco-illegale"),
    _q("GN usura", f'{GDF} (usura OR "abusivismo finanziario" OR "abusivismo creditizio")', "usura-abusivismo"),
    _q("GN normativa", 'antiriciclaggio (decreto OR circolare OR normativa OR direttiva)', "normativa"),
    _q("GN GAFI", 'GAFI riciclaggio OR Europol Italia operazione finanziaria', "internazionale"),

    # --- Internazionale (inglese) ---
    _q("GN EN FATF", 'FATF money laundering', "internazionale", "en", True),
    _q("GN EN Europol", 'Europol money laundering operation', "internazionale", "en", True),
    _q("GN EN FinCEN", 'FinCEN OR AMLA anti-money laundering enforcement', "internazionale", "en", True),
    _q("GN EN crypto crime", 'crypto laundering seizure arrest', "internazionale", "en", True),
    _q("GN EN fuel fraud", 'fuel tax fraud excise investigation Europe', "internazionale", "en", True),

    # --- Approfondimenti / divulgazione (siti specializzati, finestra piu' lunga) ---
    _q("automobilista.it", 'site:automobilista.it "Guardia di Finanza"', edu=True, days=30),
    _q("FiscoOggi", 'site:fiscooggi.it Guardia di Finanza OR antiriciclaggio', edu=True, days=30),
    _q("Altalex", 'site:altalex.com antiriciclaggio OR "reati tributari" OR "Guardia di Finanza"', edu=True, days=30),
    _q("Money.it", 'site:money.it "Guardia di Finanza"', edu=True, days=14),
    _q("Il Sole 24 Ore analisi", 'site:ilsole24ore.com "Guardia di Finanza" analisi OR approfondimento', edu=True, days=14),
    _q("GdF sito ufficiale", 'site:gdf.gov.it', edu=True, days=14),
    _q("Banca d'Italia UIF", 'site:uif.bancaditalia.it OR site:bancaditalia.it antiriciclaggio', edu=True, days=30),
    _q("Cripto IT approfondimenti", 'site:cryptonomist.ch OR site:criptovaluta.it Guardia di Finanza OR riciclaggio', edu=True, days=14),

    # --- Feed diretti di agenzie (filtrati rigidamente: devono nominare la GdF) ---
    # Se un feed cambia indirizzo il bot continua con gli altri; /status mostra quelli rotti.
    dict(name="ANSA cronaca", url="https://www.ansa.it/sito/notizie/cronaca/cronaca_rss.xml",
         hint=None, strict=True, force=False, educational=False),
    dict(name="ANSA economia", url="https://www.ansa.it/sito/notizie/economia/economia_rss.xml",
         hint=None, strict=True, force=False, educational=False),
    dict(name="Adnkronos ultimora", url="https://www.adnkronos.com/RSS_Ultimora.xml",
         hint=None, strict=True, force=False, educational=False),
    dict(name="Adnkronos cronaca", url="https://www.adnkronos.com/RSS_Cronaca.xml",
         hint=None, strict=True, force=False, educational=False),
    dict(name="Sole 24 Ore norme e tributi", url="https://www.ilsole24ore.com/rss/norme-e-tributi.xml",
         hint=None, strict=True, force=False, educational=False),
]

# Argomenti ruotati per la "Lezione del giorno" (se ANTHROPIC_API_KEY e' impostata)
LESSONS = [
    "Come funziona una frode sui carburanti: deposito fiscale, accisa e immissione in consumo",
    "La frode carosello IVA spiegata passo per passo",
    "Che cos'e' il riciclaggio: placement, layering, integration",
    "Autoriciclaggio vs riciclaggio: differenze giuridiche (artt. 648-bis e 648-ter.1 c.p.)",
    "Cosa sono le segnalazioni di operazioni sospette (SOS) e il ruolo della UIF",
    "Il Nucleo Speciale Polizia Valutaria: compiti, struttura e rapporti con UIF e DNA",
    "Tracciare i flussi cripto: come funziona l'analisi on-chain e cosa sono i mixer",
    "Il regolamento MiCA e gli obblighi dei prestatori di servizi cripto (CASP)",
    "Il trasporto transfrontaliero di contante: obblighi di dichiarazione e sanzioni",
    "Cosa sono le societa' cartiere e come le si riconosce",
    "Esterovestizione: quando una societa' estera e' in realta' italiana",
    "Il ruolo del GAFI/FATF: liste grigia e nera, raccomandazioni",
    "La nuova Autorita' europea antiriciclaggio (AMLA): cosa cambia",
    "Hawala e sistemi di trasferimento informali: come funzionano e come si contrastano",
    "Frodi sui crediti d'imposta edilizi: meccanismo e controlli",
    "Procura Europea (EPPO) e frodi ai fondi UE: competenze e casi tipici",
    "Contrabbando di tabacchi: filiera, dazi e strumenti di contrasto",
    "Usura e abusivismo finanziario: la differenza e i segnali d'allarme",
]
