"""Display language at launch. French strings also serve as stable theme IDs."""
import ctypes


def windows_language():
    # The primary language occupies the low 10 bits of a Windows LANGID.
    lang_id = ctypes.windll.kernel32.GetUserDefaultUILanguage()
    return "fr" if lang_id & 0x3FF == 0x0C else "en"


LANGUAGE = windows_language()
ENGLISH = {
    "Paramètres": "Settings",
    "Réduire les paramètres": "Hide settings",
    "Afficher les paramètres": "Show settings",
    "Seuil d'alerte": "Alert threshold",
    "L'alarme se répète jusqu'au branchement du chargeur.": "The alert repeats until you plug in your charger.",
    "Sonnerie": "Alert sound",
    "Écouter": "Listen",
    "Intervalle en secondes": "Interval in seconds",
    "Répéter toutes les": "Repeat every",
    "Position": "Position",
    "Thème": "Theme",
    "Démarrer avec Windows": "Start with Windows",
    "Tester la notification": "Test notification",
    "Réglages enregistrés. Fermer garde l'appli active.": "Settings saved. Closing this window keeps Powerly running.",
    "Quitter": "Quit",
    "Batterie faible. Branchez le chargeur.": "Low battery. Plug in your charger.",
    "En bas à droite": "Bottom right",
    "En bas à gauche": "Bottom left",
    "En haut à droite": "Top right",
    "En haut à gauche": "Top left",
    "Descente douce": "Soft descent",
    "Chute feutrée": "Gentle drop",
    "Glissade": "Glide",
    "Onde lente": "Slow wave",
    "Courbe courte": "Short sweep",
    "Lime": "Lime",
    "Menthe": "Mint",
    "Lagune": "Lagoon",
    "Bleu": "Blue",
    "Iris": "Iris",
    "Lavande": "Lavender",
    "Rose": "Pink",
    "Corail": "Coral",
    "Pêche": "Peach",
    "Ambre": "Amber",
    "Niveau indisponible": "Battery level unavailable",
    "Alimentation inconnue": "Power source unknown",
    "Branché - Charge complète": "Plugged in - Fully charged",
    "Branché - En charge": "Plugged in - Charging",
    "Branché - Charge en pause": "Plugged in - Not charging",
    "Sur batterie": "On battery",
    "Sur batterie - Environ ": "On battery - About ",
}


def translate(text):
    return text if LANGUAGE == "fr" else ENGLISH[text]
