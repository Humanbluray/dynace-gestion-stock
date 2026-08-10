import flet as ft
import datetime, os, sys
from typing import List


couleurs = {
    'indigo': {
        "main color": ft.Colors.INDIGO,
        "second color": ft.Colors.INDIGO_300,
        "third color": ft.Colors.INDIGO_50,
        "thumb color": ft.Colors.TEAL_100
    },
    "teal": {
        "main color": ft.Colors.TEAL,
        "second color": ft.Colors.TEAL_300,
        "third color": ft.Colors.TEAL_50,
        "thumb color": ft.Colors.TEAL_100
    },
    "orange": {
        "main color": ft.Colors.DEEP_ORANGE,
        "second color": ft.Colors.DEEP_ORANGE_300,
        "third color": ft.Colors.DEEP_ORANGE_50,
        "thumb color": ft.Colors.DEEP_ORANGE_100
    },
    "amber": {
        "main color": ft.Colors.AMBER,
        "second color": ft.Colors.AMBER_300,
        "third color": ft.Colors.AMBER_50,
        "thumb color": ft.Colors.AMBER_100
    },
    "brown": {
        "main color": ft.Colors.BROWN,
        "second color": ft.Colors.BROWN_300,
        "third color": ft.Colors.BROWN_50,
        "thumb color": ft.Colors.BROWN_100
    },
}

current_palette = couleurs["orange"]  # Palette par défaut

MAIN_COLOR = "#5E244E"
SECOND_COLOR = "#AA1C41"
THIRD_COLOR = ft.Colors.DEEP_PURPLE_50
RED_COLOR = "#e1040a"
GREEN_COLOR = "#308f62"

# --- Couleurs light mode ---
# BG_COLOR_LIGHT = "#F9FAFF" # normale luminosité
BG_COLOR_LIGHT = "#E0EDF5"
CARD_BG_LIGHT = "#FFFFFF"
SURFACE_COLOR_LIGHT = "#FFFFFF"   # Pour tous les containers "blancs"
TEXT_PRIMARY_LIGHT = "#212529"
TEXT_SECONDARY_LIGHT = "#6C757D"
BORDER_COLOR_LIGHT = "#E9ECEF"

# --- Couleurs dark mode ---
BG_COLOR_DARK = "#1A1A2E"
CARD_BG_DARK = "#2D2D44"
SURFACE_COLOR_DARK = "#1E1E2E"    # Fond sombre pour les containers
TEXT_PRIMARY_DARK = "#F1F5F9"
TEXT_SECONDARY_DARK = "#94A3B8"
BORDER_COLOR_DARK = "#3E3E5E"

# --- Variables globales ---
BG_COLOR = BG_COLOR_LIGHT
CARD_BG = CARD_BG_LIGHT
SURFACE_COLOR = SURFACE_COLOR_LIGHT   # Nouvelle variable
TEXT_PRIMARY = TEXT_PRIMARY_LIGHT
TEXT_SECONDARY = TEXT_SECONDARY_LIGHT
BORDER_COLOR = BORDER_COLOR_LIGHT
SHADOW_COLOR = ft.Colors.with_opacity(0.08, ft.Colors.BLACK)


# Usefull functions________________________________

def format_milliers_fr(nombre):
    return "{:,.0f}".format(nombre).replace(",", " ")


def format_time(time_number: int) -> str:
    if time_number <= 9: 
        return f"0{time_number}"
    else:
        return time_number
    
    
def write_time():
    now = datetime.datetime.now()
    return f"{format_time(now.hour)}:{format_time(now.minute)}:{format_time(now.second)}"


def ecrire_date(date: str):
    annee = date[0:4]
    mois = date[5:7]
    jour = date[8::]
    
    return f"{jour}-{mois}-{annee}"



def create_objet_date(date: str):
    year = date[0:4]
    month = date[5:7]
    day = date[8::]
    objet_date = datetime.date(int(year), int(month), int(day))
    return objet_date


def get_next_period(month: int, year: int):
    if month == 12:
        next_month = 1
        next_year = year + 1
    else:
        next_month = month + 1
        next_year = year
    
    return (next_month, next_year)


def get_previous_period(month: int, year: int):
    if month == 1:
        next_month = 12
        next_year = year - 1
    else:
        next_month = month - 1
        next_year = year
    
    return (next_month, next_year)


def separateur_milliers(value):
    try:
        # conversion en float ou int automatiquement
        num = float(value)
        # test si nombre entier
        if num.is_integer():
            return format(int(num), ",")
        return format(num, ",")
    except ValueError:
        return value  # si ce n’est pas un nombre
    

def resource_path(relative_path):
    """
    Obtient le chemin absolu vers la ressource dans l'environnement PyInstaller
    (en utilisant sys._MEIPASS) ou dans le dossier du projet (mode dev).
    """
    try:
        # Chemin dans l'environnement PyInstaller (dist/main/_internal)
        base_path = sys._MEIPASS 
    except Exception:
        # Chemin en mode développement (dossier du projet)
        base_path = os.path.abspath(".") 
        
    # On ajoute "assets/" au chemin si l'on ne le met pas dans le code appelant
    # Attention : la destination dans PyInstaller est 'assets/'
    # Donc le chemin complet est base_path/assets/fonts/Figtree-*.ttf
    return os.path.join(base_path, relative_path)

