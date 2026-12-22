"""French wording of the benchmark corpus: sentence pools and business notices.

Fields in braces are filled by dlpgen.french. Two constraints on the wording:

* no comment on the fictitious nature of the data outside the banner, because the
  benchmark flags model outputs that make one;
* no person is named except account holders, because every name in a document must
  be in the ground truth.

Holders are called "la relation" (usual banking wording), which avoids guessing a
gender from a first name.
"""

MONTHS = (
    "janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
    "septembre", "octobre", "novembre", "décembre",
)
SEGMENTS = ("banque privée", "clientèle de détail", "clientèle entrepreneurs")
RISK_PROFILES = ("prudent", "équilibré", "dynamique")

# Postal codes are outside the real ranges on purpose, as in dlpgen.values.
ADDRESSES = {
    "CH": (("Rue de l'Exemple", "0000", "Exempleville"), ("Chemin du Modèle", "0001", "Beispielstadt")),
    "LU": (("Rue de l'Exemple", "L-0000", "Synthville"), ("Route Imaginaire", "L-0001", "Testange")),
}

# --- Tabular extracts ---------------------------------------------------------------------

IBAN_CONTEXTS = (
    "Liste des comptes préparée par le chargé de relation pour la revue trimestrielle.",
    "Relevé des comptes ouverts, transmis à l'équipe en charge du rapprochement mensuel.",
    "Comptes à contrôler avant l'envoi des avis de fin de période.",
    "Extrait demandé par le service des opérations après la migration des comptes.",
    "État des comptes actifs, établi pour préparer le prochain entretien annuel.",
)
CLIENT_ID_CONTEXTS = (
    "Liste des numéros client du portefeuille, à relire par le chargé de relation.",
    "Clients rattachés à l'équipe après la réorganisation des segments.",
    "Portefeuille à répartir entre les chargés de relation avant la fin du mois.",
    "Personnes à contacter dans le cadre de la mise à jour des conditions générales.",
    "Extraction du système central, triée par date de dernière visite.",
)
KYC_CONTEXTS = (
    "Dossier de revue KYC périodique, soumis à l'approbation de la conformité.",
    "Synthèse des vérifications d'identité et de l'origine des fonds pour la revue annuelle.",
    "Dossiers à compléter à la suite du dernier contrôle de la conformité.",
    "Éléments réunis par le chargé de relation avant la séance du comité d'acceptation.",
    "Mise à jour des données d'identification, demandée tous les trois ans.",
)
CARD_CONTEXTS = (
    "Demandes de remplacement de carte à traiter par le service client.",
    "Cartes arrivant à échéance, à renouveler avant la fin du trimestre.",
    "Cartes signalées comme défectueuses et en attente d'un nouvel envoi.",
    "Commandes de cartes supplémentaires reçues par la messagerie sécurisée.",
    "Cartes dont la limite mensuelle doit être revue avec le titulaire.",
)

# --- Client file note ---------------------------------------------------------------------

NOTE_TITLES = ("Note au dossier client", "Compte rendu d'entretien client", "Note de suivi de la relation")

NOTE_OPENINGS = (
    "Entretien tenu le {date} avec {holder}, numéro client {client_id}, segment {segment}.",
    "Cette note résume l'échange du {date} avec {holder}. La relation est enregistrée sous le numéro client "
    "{client_id} et relève du segment {segment}.",
    "{holder} a pris contact avec nous le {date} pour faire le point sur son dossier. Numéro client : {client_id}. "
    "Segment : {segment}.",
    "Le {date}, le chargé de relation a rencontré {holder} en agence. Le dossier porte le numéro client {client_id} "
    "dans le segment {segment}.",
    "À la suite d'une demande de {holder} reçue le {date}, nous avons rouvert le dossier du client {client_id}, "
    "rattaché au segment {segment}.",
)

NOTE_BACKGROUNDS = (
    "La relation est ouverte depuis {years} ans et n'a connu aucun incident de paiement.",
    "Le profil de risque retenu est {risk} et la dernière revue périodique a eu lieu en {month}.",
    "Les avoirs confiés s'élèvent à environ {amount} {currency}, répartis entre liquidités et fonds de placement.",
    "Le chargé de relation suit ce dossier depuis {years} ans et en connaît bien l'historique.",
    "Les échanges se font par la messagerie sécurisée, avec un point téléphonique chaque trimestre.",
    "Les revenus proviennent surtout d'une activité salariée, complétée par des loyers.",
    "Un mandat de gestion est en place depuis {years} ans et sa performance est jugée satisfaisante.",
    "La relation consulte ses comptes en ligne et vient rarement en agence.",
    "La dernière mise à jour des données personnelles et fiscales a été faite en {month}.",
)

NOTE_ONE_ACCOUNT = (
    "Les opérations passent par le compte {iban_1}, tenu en {currency}.",
    "Le compte concerné est le {iban_1}, qui sert aussi aux paiements courants.",
    "L'IBAN à utiliser pour ce dossier est {iban_1} ; il a été vérifié pendant l'échange.",
    "Les fonds doivent arriver sur le compte {iban_1}, ouvert dans nos livres en {currency}.",
)
NOTE_TWO_ACCOUNTS = (
    "Deux comptes sont concernés : {iban_1} pour les paiements courants et {iban_2} pour l'épargne.",
    "Le compte principal est le {iban_1}, tandis que le compte {iban_2} reçoit les revenus de placement.",
    "Les virements partent du compte {iban_1} et le solde reste sur le compte {iban_2}.",
    "Le dossier mentionne l'IBAN {iban_1}, utilisé au quotidien, ainsi que l'IBAN {iban_2}, réservé au projet.",
)

# One purpose per note: a request, its details, and the open point. One sentence is drawn from each.
NOTE_PURPOSES = {
    "property": (
        (
            "La demande porte sur le financement d'une résidence principale, pour un prix d'achat proche de {amount} "
            "{currency}.",
            "Un projet immobilier est en cours et la relation souhaite emprunter environ {amount} {currency} auprès de "
            "la banque.",
            "Nous avons parlé d'un prêt hypothécaire de {amount} {currency} destiné à l'achat d'un appartement.",
        ),
        (
            "L'apport personnel viendrait de l'épargne disponible, sans vente de titres, et la signature chez le "
            "notaire est prévue en {month}.",
            "Une partie des fonds de placement serait vendue pour constituer l'apport, si possible avant {month}.",
            "Le vendeur attend une confirmation de financement en {month}, ce qui laisse peu de temps pour l'expertise "
            "du bien.",
        ),
        (
            "Il manque encore les trois dernières fiches de salaire et le projet d'acte de vente.",
            "Le service des crédits doit confirmer le taux et la durée avant toute promesse écrite.",
            "La capacité de remboursement a été jugée suffisante, sous réserve de l'estimation de l'expert.",
        ),
    ),
    "inheritance": (
        (
            "La relation attend une somme d'environ {amount} {currency} provenant d'une succession familiale.",
            "L'échange a porté sur l'arrivée prochaine d'un héritage, estimé à {amount} {currency}.",
            "Une succession ouverte récemment devrait augmenter les avoirs de près de {amount} {currency}.",
        ),
        (
            "Le notaire prévoit un premier versement en {month}, puis un solde après la vente d'un bien.",
            "Les héritiers se sont mis d'accord sur le partage et le virement est annoncé pour {month}.",
            "Le règlement complet prendra plusieurs mois, car un des biens se trouve à l'étranger.",
        ),
        (
            "Le certificat d'héritier et le décompte du notaire doivent être versés au dossier avant la réception des "
            "fonds.",
            "La conformité demandera un justificatif de l'origine des fonds dès la première entrée.",
            "Aucun placement n'est décidé à ce stade : les fonds resteront en liquidités jusqu'au prochain rendez-vous.",
        ),
    ),
    "business_sale": (
        (
            "La relation prépare la vente de son entreprise, avec un produit attendu de {amount} {currency}.",
            "Une cession de parts sociales est en négociation pour un montant proche de {amount} {currency}.",
            "Nous avons abordé la transmission de la société familiale, évaluée à {amount} {currency}.",
        ),
        (
            "L'acheteur a signé une lettre d'intention et l'opération devrait aboutir en {month}.",
            "Un quart du prix sera bloqué pendant un an en garantie, le reste étant versé en {month}.",
            "Les discussions avancent lentement et rien ne sera signé avant {month}, selon le conseil juridique.",
        ),
        (
            "Le contrat de cession et les derniers comptes annuels sont à demander au conseil juridique.",
            "Une réunion avec notre spécialiste en planification patrimoniale est à organiser avant la signature.",
            "L'impact fiscal n'a pas été étudié et la relation consultera son propre fiscaliste.",
        ),
    ),
    "retirement": (
        (
            "La relation souhaite préparer son départ à la retraite et disposer d'un revenu régulier.",
            "L'entretien a porté sur la retraite, prévue dans {years} ans, et sur le niveau de vie souhaité ensuite.",
            "La question principale était de savoir comment transformer l'épargne en rente complémentaire.",
        ),
        (
            "Un versement annuel de {amount} {currency} est envisagé à partir de {month}.",
            "Un capital de {amount} {currency} pourrait être placé progressivement, à raison d'une tranche par trimestre.",
            "Le besoin est estimé à {amount} {currency} sur dix ans, hors dépenses de santé.",
        ),
        (
            "Une simulation avec deux scénarios de marché sera présentée au prochain rendez-vous.",
            "Le relevé de la caisse de pension est attendu pour affiner le calcul.",
            "Le mandat de gestion actuel devra être adapté si la part en actions diminue.",
        ),
    ),
    "service_provider": (
        (
            "La relation signale que ses relevés n'arrivent plus dans l'espace en ligne depuis {month}.",
            "Un changement d'adresse n'a pas été repris par notre prestataire d'impression, malgré un rappel en {month}.",
            "Le dossier numérisé en {month} par notre prestataire d'archivage est incomplet.",
        ),
        (
            "Le prestataire a besoin des références du dossier pour corriger l'erreur de son côté.",
            "Une première vérification interne montre que les données sont correctes dans notre système central.",
            "L'incident concerne aussi un virement de {amount} {currency}, dont l'avis n'a jamais été envoyé.",
        ),
        (
            "Il faut transmettre la demande au prestataire et obtenir une date de correction.",
            "La relation attend une réponse écrite et un geste commercial n'est pas exclu.",
            "Une copie des documents manquants devra être envoyée par courrier en attendant.",
        ),
    ),
}

NOTE_CLOSINGS = (
    "Prochain contact prévu en {month}, par téléphone.",
    "Le chargé de relation enverra un résumé écrit d'ici la fin de la semaine.",
    "Aucune autre demande n'a été exprimée pendant l'échange.",
    "Le dossier reste ouvert jusqu'à la réception des pièces manquantes.",
    "La relation préfère être jointe en fin de journée et ne souhaite pas recevoir de courrier papier.",
    "Un rappel a été placé dans l'agenda de l'équipe pour {month}.",
    "Les conditions tarifaires actuelles ont été confirmées, sans remise supplémentaire.",
    "Une copie de cette note est classée dans le dossier électronique de la relation.",
)

# --- N1: ordinary business content, no person, account or identifier -------------------------

# topic: (title, paragraphs)
NOTICES = {
    "facilities": (
        "Travaux au {floor} étage",
        (
            "Les salles de réunion du {floor} étage seront repeintes à partir du {date}. Les travaux dureront environ "
            "{count} jours ouvrables et le bruit devrait rester limité.",
            "Pendant cette période, merci de réserver les salles des autres étages dans l'outil habituel. Les "
            "réservations déjà faites seront déplacées automatiquement et chaque organisateur recevra un message.",
            "Le mobilier sera stocké dans le couloir nord, qui restera accessible en cas d'évacuation. Pour toute "
            "question, contactez le service des bâtiments.",
        ),
    ),
    "event": (
        "Invitation à la rencontre annuelle du personnel",
        (
            "La rencontre annuelle du personnel aura lieu le {date} dans le grand auditorium. L'accueil commence à "
            "seize heures et la partie officielle durera moins d'une heure.",
            "La direction présentera les résultats de l'année et les priorités des prochains mois. {count} ateliers "
            "suivront, sur la sécurité, la qualité du service et la formation.",
            "Un buffet sera servi en fin de journée. Merci de vous inscrire sur l'intranet et de signaler toute "
            "allergie alimentaire au moins une semaine à l'avance.",
        ),
    ),
    "it_notice": (
        "Interruption prévue de la messagerie",
        (
            "Une mise à jour de la messagerie est planifiée dans la nuit du {date}. Le service sera indisponible "
            "pendant environ {count} heures et aucun message ne sera perdu.",
            "Avant de quitter le bureau, enregistrez vos brouillons et laissez votre poste allumé. Au redémarrage, le "
            "système vous demandera de vous reconnecter une seule fois.",
            "Les téléphones professionnels seront mis à jour le lendemain. En cas de difficulté, ouvrez un ticket "
            "auprès du support informatique en décrivant le message affiché à l'écran.",
        ),
    ),
    "hr": (
        "Nouvelles règles de télétravail",
        (
            "À partir du {date}, le télétravail sera possible jusqu'à {count} jours par semaine pour les fonctions "
            "compatibles. L'accord du responsable d'équipe reste nécessaire.",
            "Chaque équipe choisit un jour de présence commun, afin de garder des moments d'échange. Les nouveaux "
            "collaborateurs travaillent sur site pendant leurs trois premiers mois.",
            "Le règlement complet est publié sur l'intranet, avec une liste de questions fréquentes. Le service des "
            "ressources humaines organise une séance d'information ouverte à tous.",
        ),
    ),
    "canteen": (
        "Changements au restaurant d'entreprise",
        (
            "Le restaurant d'entreprise change de carte le {date}. {count} plats seront proposés chaque jour, dont un "
            "plat végétarien, avec des produits de saison venant de la région.",
            "Les horaires sont élargis d'une demi-heure pour réduire l'attente à midi. Le paiement se fait désormais "
            "avec le badge, que l'on peut recharger à la borne située près de l'entrée.",
            "Une boîte à idées est installée à la sortie. Les remarques seront lues chaque mois avec l'exploitant et "
            "un bilan sera publié avant l'été.",
        ),
    ),
    "mobility": (
        "Stationnement et mobilité",
        (
            "Le parking souterrain sera fermé à partir du {date} pour le remplacement de l'éclairage. La fermeture est "
            "prévue pour {count} jours et le parking extérieur restera ouvert.",
            "Nous encourageons l'usage des transports publics et du vélo. Un abri supplémentaire a été installé dans la "
            "cour, avec des prises pour les vélos électriques.",
            "Les places réservées aux personnes à mobilité réduite sont maintenues près de l'entrée principale. "
            "L'accueil peut fournir un plan des accès provisoires.",
        ),
    ),
}

# --- N2: near misses, presented as rejected input ---------------------------------------------

NEAR_MISS_TITLE = "Rejets de saisie"
NEAR_MISS_CONTEXTS = (
    "Références refusées par le contrôle de format, à corriger par le service qui les a saisies.",
    "Saisies bloquées lors du dernier import, avec le motif du rejet.",
)
NEAR_MISS_REASONS = {
    "iban": "clé de contrôle incorrecte",
    "client_id": "longueur incorrecte",
    "card": "numéro refusé par le contrôle",
}
NEAR_MISS_NOTE = (
    "Le contrôle de format du {date} a rejeté plusieurs références saisies à la main. Aucune n'a été enregistrée dans "
    "le système central et les opérations liées sont suspendues.",
    "La référence de compte {iban_1} comporte une clé de contrôle incorrecte. La même erreur touche la référence "
    "{iban_2}, recopiée depuis un formulaire papier.",
    "Deux numéros de dossier sont trop courts : {client_id_1} dans le premier lot et {client_id_2} dans le second. Un "
    "chiffre a sans doute été oublié pendant la saisie.",
    "Enfin, le numéro de carte {card_1} ne passe pas le contrôle habituel et le numéro {card_2} non plus. Le service "
    "concerné doit reprendre les formulaires d'origine, corriger les valeurs et relancer l'import.",
)
