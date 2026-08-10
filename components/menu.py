import flet as ft
from components.menu_item import ItemMenu
from views.sections.factures import Factures
from views.sections.persons import Personnes
from views.sections.produits import Produits
# from views.sections.stocks import Stocks
# from views.sections.reservations import Reservations
# from views.sections.dashboard import Board
# from views.sections.produits import Inventory

roles = {
    'board' : {'admin': True, 'secretaire': False},
    'sales' : {'admin': True, 'secretaire': True},
    'produits' : {'admin': True, 'secretaire': True},
    'entrées' : {'admin': True, 'secretaire': True},
    'reservations' : {'admin': True, 'secretaire': True},
    'personnes' : {'admin': True, 'secretaire': True},
}


class NavBar(ft.Column):
    def __init__(self, cp: object):
        super().__init__(
            expand=True, 
        )
        # container parent _____________________________________________________
        self.cp = cp
        # role = self.cp.page.client_storage.get('role')
        role = 'admin'
        
        # items ____________________________________________________________________________
        self.sales = ItemMenu(
            'Factures', ft.Icons.MONETIZATION_ON_OUTLINED, 
            ft.Icons.MONETIZATION_ON, roles['sales'][role]
        )
        self.products = ItemMenu(
            'Produits', ft.Icons.HOME_OUTLINED, 
            ft.Icons.HOME, roles['produits'][role]
        )
        self.persons = ItemMenu(
            "personnes", ft.Icons.PERSON_OUTLINE_OUTLINED,
            ft.Icons.PERSON, roles['personnes'][role]
        )
        
        self.children = [self.sales, self.products, self. persons]

        for child in self.children:
            child.on_click = self.click_on_menu

        self.controls=[
            self.sales, self.products, self.persons
        ]

    def click_on_menu(self, e):
        for child in self.children:
            child.set_is_clicked_false()
            child.is_clicked = False
            child.update()

        e.control.set_is_clicked_true()
        e.control.is_clicked = True
        e.control.update()

        self.cp.my_content.controls.clear()
        
        if e.control.name.value.lower() == "factures".lower():
            self.cp.my_content.controls.append(
                Factures(self.cp) # self.cp = page parent -> Home
            )
        
        elif e.control.name.value.lower() == "personnes".lower():
            self.cp.my_content.controls.append(
                Personnes(self.cp)
            )
        
        elif e.control.name.value.lower() == "Produits".lower():
            self.cp.my_content.controls.append(
                Produits(self.cp)
            )

        else:
            print("ok")

        self.cp.my_content.update()
















