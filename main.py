import flet as ft
from views.login import Login
from views.home import Home
from views.configuration import Configuration
import os
import sys  # Import nécessaire pour PyInstaller
from database.database import DatabaseManager
from utils import resource_path

# ---------------------------------------------


SIGNIN_ROUTE = "/"
HOME_ROUTE = '/home'
CONFIG_ROUTE = "/config"

# initialise the database...
# (Assurez-vous que db_init() utilise aussi resource_path si elle accède à un fichier de base de données externe)
my_database = DatabaseManager()

def main(page: ft.Page):
    # --- MODIFICATION CLÉ : UTILISATION DE resource_path POUR LES POLICES ----
    page.fonts = {
        # Le chemin relatif est maintenant basé sur la destination de --add-data, 
        # soit 'assets/' (plus 'fonts/' pour le sous-dossier)
        "PPR": resource_path("assets/fonts/Figtree-Regular.ttf"),
        "PPM": resource_path("assets/fonts/Figtree-Medium.ttf"),
        "PPB": resource_path("assets/fonts/Figtree-Bold.ttf"),
        "PEB": resource_path("assets/fonts/Figtree-ExtraBold.ttf"),  
        "PPI": resource_path("assets/fonts/Figtree-Italic.ttf"),
        "PME": resource_path("assets/fonts/Figtree-Medium.ttf"),
        "PPL": resource_path("assets/fonts/Figtree-Light.ttf"),
    } 
    # ----------------------------------------------------------------------
    
    page.theme_mode = ft.ThemeMode.LIGHT
    page.title = "Sales Management System"
    page.db = my_database  # Stockez l'instance de la base de données dans la page pour un accès global
    page.window.height = 900
    page.window.width = 1500
    
    route_views = {
        SIGNIN_ROUTE: Login,
        HOME_ROUTE: Home,
        CONFIG_ROUTE: Configuration
    }

    def route_change(event: ft.RouteChangeEvent):
        page.views.clear()
        current_route = event.route

        if current_route in route_views:
            page.views.append(route_views[current_route](page))
            page.update()

        else:
            page.views.append(Login(page))
            page.update()
    
    def view_pop(view):
        top_view = page.views[-1]
        page.go(top_view.route)


    # Ces lignes lient vos fonctions aux événements de la page
    page.on_route_change = lambda e: route_change(e)
    page.on_view_pop = view_pop
    page.go(page.route)

    # Initialisation de la vue de départ
    page.go(page.route)

    
if __name__ == "__main__":
    port = int(os.getenv('PORT', 8080))
    ft.app(
        target=main, assets_dir="assets", route_url_strategy="defaut",
        # view=ft.AppView.FLET_APP,
        # port=port  # Ligne commentée pour éviter l'erreur 10048
    )
    