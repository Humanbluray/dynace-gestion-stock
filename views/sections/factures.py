import flet as ft 
from styles import datatable_style, login_style, drop_style, radio_style, stat_style
from components.components import MyButton, ActionButton
from utils import ecrire_date
import datetime
from utils import resource_path, BG_COLOR


class Factures(ft.Container):
    def __init__(self, cp: object):
        super().__init__(
            expand=True
        )
        self.cp = cp
        self.table = ft.DataTable(
            **datatable_style,
            columns=[
                ft.DataColumn(ft.Text("")),
                ft.DataColumn(
                    ft.Row(
                        controls=[
                            ft.Image(src=resource_path("assets/icons/calendar-fold-grey.svg"), width=20, height=20),
                            ft.Text("Date")
                        ]
                    )
                ),
                ft.DataColumn(
                    ft.Row(
                        controls=[
                            ft.Image(src=resource_path("assets/icons/file-axis-3d.svg"), width=20, height=20),
                            ft.Text("N° Facture")
                        ]
                    )
                ),
                ft.DataColumn(
                    ft.Row(
                        controls=[
                            ft.Image(src=resource_path("assets/icons/file-sliders.svg"), width=20, height=20),
                            ft.Text("Claim code")
                        ]
                    )
                ),
                ft.DataColumn(
                    ft.Row(
                        controls=[
                            ft.Image(src=resource_path("assets/icons/user-grey.svg"), width=20, height=20),
                            ft.Text("Nom")
                        ]
                    )
                ),
                ft.DataColumn(ft.Text("Actions")),
            ],
            
        )
        self.filter_button = ft.TextField(
            **login_style, label="Chercher", width=300, prefix_icon=ft.Icons.SEARCH,
            on_change=self.search_datas, capitalization=ft.TextCapitalization.CHARACTERS
        )
        
        # Choix du type de mouvement
        self.mvt_type = ft.RadioGroup(
            content=ft.Column(
                controls=[
                    ft.Radio(**radio_style, value="1", label="Facture".upper()),
                    ft.Radio(**radio_style, value="2", label="Achat direct".upper()),
                    ft.Radio(**radio_style, value="3", label="Réservation".upper()),
                ]
            ),
            value="1", 
        )
        self.valid_choice = MyButton(
            title="Valider", my_icon=None, my_width=None, 
            click=self.open_new_facture_window
        )
             
        # widgets of new facture window
        self.new_bill_number = ft.TextField(
            **login_style, label="N° Facture", width=220, prefix_icon=ft.Icons.LAYERS_OUTLINED,
            capitalization=ft.TextCapitalization.CHARACTERS
        )
        self.new_pcc = ft.TextField(
            **login_style, label="Product claim code", width=170, prefix_icon=ft.Icons.LABEL_IMPORTANT_OUTLINE,
            capitalization=ft.TextCapitalization.CHARACTERS
        )
        self.new_person = ft.Dropdown(
            **drop_style, label="Nom", width=320, prefix_icon=ft.Icons.PERSON_OUTLINE_OUTLINED,
            hint_text="--sélectionner--"
        )
        self.new_product = ft.Dropdown(
            **drop_style, label="Produit", width=320, prefix_icon=ft.Icons.DISCOUNT_OUTLINED,
            hint_text="--sélectionner--"
        )
        self.new_qte_com = ft.TextField(
            **login_style, label="Commandée", width=120, input_filter=ft.NumbersOnlyInputFilter(), text_align=ft.TextAlign.RIGHT,
            value="0"
        )
        self.new_qte_liv = ft.TextField(
            **login_style, label="Livrée", width=120, input_filter=ft.NumbersOnlyInputFilter(), text_align=ft.TextAlign.RIGHT,
            value="0"
        )
        self.product_table = ft.DataTable(
            **datatable_style,
            columns=[
                ft.DataColumn(ft.Text("produit")),
                ft.DataColumn(ft.Text("Qté commandée")),
                ft.DataColumn(ft.Text("Qté livrée")),
                ft.DataColumn(ft.Text("Qté restante")),
            ]
        )
        self.verif_icon = ft.Image(src="icons/file-check.svg", width=35, height=35, visible=True)
        self.total_items = ft.Text("0 item",size=16, font_family="PEB")
        
        
        # |||||||||||||| Facture details layout |||||||||||||||
        self.see_bill_number = ft.TextField(
            **login_style, label="N° Facture", width=220, prefix_icon=ft.Icons.LAYERS_OUTLINED,
        )
        self.see_pcc = ft.TextField(
            **login_style, label="Product claim code", width=170, prefix_icon=ft.Icons.LABEL_IMPORTANT_OUTLINE,
        )
        self.see_date = ft.TextField(
            **login_style, label="Date", width=170, prefix_icon=ft.Icons.CALENDAR_MONTH_OUTLINED, disabled=True
        )
        self.see_person = ft.TextField(
            **login_style, label="Nom", width=320, prefix_icon=ft.Icons.PERSON_OUTLINE_OUTLINED, disabled=True
        )
        self.see_nb_lines = ft.Text(size=16, font_family="PPM")
        self.see_total_restants = ft.Text(size=16, font_family="PPM")
        self.see_status = ft.Text(size=16, font_family="PPM")
        self.sold_button = MyButton(
            "Solder facture", ft.Icons.MONETIZATION_ON_OUTLINED, None, 
            self.solder_une_facture
        )
        self.edit_button = MyButton(
            "Modifier infos", ft.Icons.EDIT, None, self.edit_facture_infos
        )
        self.selected_id_facture = 0
        
        self.details_table = ft.DataTable(
            **datatable_style,  
            columns=[
                ft.DataColumn(ft.Text("produit")),
                ft.DataColumn(ft.Text("Qté commandée")),
                ft.DataColumn(ft.Text("Qté livrée")),
                ft.DataColumn(ft.Text("Qté restante")),
            ]
        )
        self.statut_facture = ft.Text(size=16, font_family="PPM")
        
        #------Main layout -----
        self.content= ft.Column(
            expand=True,
            controls=[
                ft.Column(
                    controls=[
                        ft.Text("Gestion des Factures", size=24, font_family="PEB"),
                        ft.Text(
                            "Gérer les factures de vos personnes", size=14, font_family='PPM', color='grey'
                        )
                    ], spacing=0
                ),
                ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
                ft.Container(
                    bgcolor=BG_COLOR, padding=20, border_radius=10,
                    content=ft.Row(
                        controls=[
                            self.filter_button,
                            MyButton(
                                "Nouvelle facture", my_width=None, my_icon=ft.Icons.ADD,
                                click=self.open_type_facture_container, 
                            )
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                    )
                ),
                ft.Divider(height=10, thickness=1, color=ft.Colors.TRANSPARENT),
                ft.ListView(
                    expand=True, controls=[self.table],
                ),
                ft.Divider(height=20, thickness=1, color=ft.Colors.TRANSPARENT),
                ft.Row(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.CIRCLE, size=16, color="red600"),
                                ft.Text("Facture non Soldée", size=15, font_family='PPM', color='grey')
                            ]
                        ),
                        ft.Text("|", size=16, font_family="PPL", color="grey"),
                        ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.CIRCLE, size=16, color="green600"),
                                ft.Text("Facture soldée", size=15, font_family='PPM', color='grey')
                            ]
                        )
                    ],
                    alignment=ft.MainAxisAlignment.END,
                    spacing=20
                )
            ]
        )
        
        # formulaire modifier container
        self.edit_claim_code = ft.TextField(
            **login_style, width=180, prefix_icon=ft.Icons.LABEL_IMPORTANT_OUTLINE_ROUNDED,
            disabled=True
        )
        self.edit_facture_number = ft.TextField(
            **login_style, width=180, prefix_icon=ft.Icons.DISCOUNT_OUTLINED, disabled=True
        )
        self.edit_person = ft.TextField(
            **login_style, width=300, prefix_icon=ft.Icons.PERSON_OUTLINE_OUTLINED, disabled=True
        )
        self.edit_product = ft.Dropdown(
            **drop_style, label="Produit", width=320, prefix_icon=ft.Icons.DISCOUNT_OUTLINED,
            hint_text="--sélectionner--"
        )
        self.edit_qte_com = ft.TextField(
            **login_style, label="Commandée", width=120, input_filter=ft.NumbersOnlyInputFilter(), text_align=ft.TextAlign.RIGHT,
            value="0"
        )
        self.edit_facture_id: int = 0
        
        self.edit_product_table = ft.DataTable(
            **datatable_style,
            columns=[
                ft.DataColumn(ft.Text("produit")),
                ft.DataColumn(ft.Text("Qté commandée")),
                ft.DataColumn(ft.Text("Actions")),
            ]
        )

        # |||||||||||||| Facture details layout |||||||||||||||
        self.partial_bill_number = ft.TextField(
            **login_style, label="N° Facture", width=220, prefix_icon=ft.Icons.LAYERS_OUTLINED,
        )
        self.partial_pcc = ft.TextField(
            **login_style, label="Product claim code", width=170, prefix_icon=ft.Icons.LABEL_IMPORTANT_OUTLINE,
        )
        self.partial_date = ft.TextField(
            **login_style, label="Date", width=170, prefix_icon=ft.Icons.CALENDAR_MONTH_OUTLINED, disabled=True
        )
        self.partial_person = ft.TextField(
            **login_style, label="Nom", width=320, prefix_icon=ft.Icons.PERSON_OUTLINE_OUTLINED, disabled=True
        )
        self.partial_nb_lines = ft.Text(size=16, font_family="PPM")
        self.partial_total_restants = ft.Text(size=16, font_family="PPM")
        self.partial_status = ft.Text(size=16, font_family="PPM")
        self.partial_details = ft.ListView(spacing=20, expand=True, divider_thickness=1)
        
        # Variables
        self.all_factures: list = []
        self.edit_panier: list = []
        self.panier: list = []
        self.load_datas()
        self.load_lists()
    
    def load_lists(self):
        # chargement de la liste des noms
        names = self.cp.page.db.get_names_list()
        
        self.new_person.options.clear()
        for name in names:
            self.new_person.options.append(
                ft.dropdown.Option(
                    key=name['id'], text=name['nom'].upper()
                )
            )
        
        # chargement de la liste des produits
        products = self.cp.page.db.get_products_list()
        self.new_product.options.clear()
        for product in products:
            self.new_product.options.append(
                ft.dropdown.Option(
                    key=product['id'], text=product['nom'].upper()
                )
            )
            self.edit_product.options.append(
                ft.dropdown.Option(
                    key=product['id'], text=product['nom'].upper()
                )
            )
        
    def load_datas(self): 
        datas = self.cp.page.db.get_factures()  
        self.all_factures = datas
        self.table.rows.clear()
        
        for d, data in enumerate(datas): 
            
            # on affiche seulement les 50 premiers résultats
            if d < 100:
                
                if self.cp.page.db.get_qte_restante_by_facture_id(data['id']) == 0:
                    color = ft.Colors.GREEN_600
                    bgcolor = ft.Colors.GREEN_600
                
                else:
                    color = ft.Colors.RED_600
                    bgcolor = ft.Colors.RED_600
            
                self.table.rows.append(
                    ft.DataRow(
                        cells=[
                            ft.DataCell(
                                ft.Container(
                                    bgcolor=bgcolor, width=16,
                                    border=ft.border.all(1, color), shape=ft.BoxShape.CIRCLE, 
                                )
                            ),
                            ft.DataCell(ft.Text(ecrire_date(data['date']))),
                            ft.DataCell(ft.Text(data['numero'])),
                            ft.DataCell(ft.Text(data['numero_cc'])),
                            ft.DataCell(ft.Text(data['nom'].upper())),
                            ft.DataCell(
                                ft.Row(
                                    controls=[
                                        ActionButton(resource_path("assets/icons/list-collapse.svg"), data, self.open_facture_details),
                                        ActionButton(resource_path("assets/icons/pencil-line.svg"), data, self.open_edit_facture_container),
                                        ActionButton(
                                            resource_path("assets/icons/activity-grey.svg"), data,
                                            self.open_partial_facture_container
                                        ),
                                        ActionButton(
                                            resource_path("assets/icons/trash-2.svg"), data,
                                            self.delete_facture
                                        ),
                                    ]
                                )
                            ),
                        ],
                    )
                )
                
        # self.cp.page.update()   

    def search_datas(self, e):    
        print("longueur factures", len(self.all_factures))
        print(self.all_factures[0])
        search = self.filter_button.value.lower() if self.filter_button.value is not None else ""
        
        filtered_datas = list(
            filter(
                lambda x:  search in x['nom'].lower() or search in x['numero'].lower() or search in x['numero_cc'].lower(), self.all_factures
            )
        )
        self.table.rows.clear()
        
        for d, data in enumerate(filtered_datas): 
            
            if self.cp.page.db.get_qte_restante_by_facture_id(data['id']) == 0:
                color = ft.Colors.GREEN_600
                bgcolor = ft.Colors.GREEN_600
            
            else:
                color = ft.Colors.RED_600
                bgcolor = ft.Colors.RED_600
            
            if d < 100:
                self.table.rows.append(
                    ft.DataRow(
                        cells=[
                            ft.DataCell(
                                ft.Container(
                                    bgcolor=bgcolor, width=16,
                                    border=ft.border.all(1, color), shape=ft.BoxShape.CIRCLE, 
                                )
                            ),
                            ft.DataCell(ft.Text(ecrire_date(data['date']))),
                            ft.DataCell(ft.Text(data['numero'])),
                            ft.DataCell(ft.Text(data['numero_cc'])),
                            ft.DataCell(ft.Text(data['nom'].upper())),
                            ft.DataCell(
                                ft.Row(
                                    controls=[
                                        ActionButton(resource_path("assets/icons/list-collapse.svg"), data, self.open_facture_details),
                                        ActionButton(resource_path("assets/icons/pencil-line.svg"), data, self.open_edit_facture_container),
                                        ActionButton(
                                            resource_path("assets/icons/activity-grey.svg"), data,
                                            self.open_partial_facture_container
                                        ),
                                    ]
                                )
                            ),
                        ],
                    )
                )
        
        self.cp.page.update()   

    def delete_facture(self, e):
        self.cp.page.db.delete_facture(e.control.data['id'])
        self.cp.show_alert(
            "Facture supprimée", ft.Icons.INFO, ft.Colors.RED
        )
        self.load_datas()
        self.cp.page.update()

    def open_new_facture_window(self, e):
        # On vide tous les controles du container
        self.cp.form_new_bill.controls.clear()
        self.cp.hide_container(self.cp.type_facture_container)
        self.cp.page.update()
        
        if self.mvt_type.value == "1":
            for widget in (self.new_bill_number, self.new_pcc, self.new_person, self.new_product,
                           self.new_qte_com, self.new_qte_liv,):
                widget.value = None
                
            self.cp.form_new_bill.controls = [
                ft.Container(
                    padding=20,
                    border=ft.border.only(bottom=ft.BorderSide(1, "#e0e0e0")),
                    content=ft.Row(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Text(f"Nouvelle facture", size=24, font_family="PEB"),
                                ],
                                spacing=10
                            ),
                            ft.Container(
                                content=ft.Image(resource_path("assets/icons/x.svg"), width=20, height=20),
                                on_click=self.close_new_facture_window, bgcolor="#f0f0f6"
                            )
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                    ),
                ),
                ft.Container(
                    padding=ft.padding.only(left=20, right=20, bottom=20),
                    expand=True,
                    content=ft.Container(
                        content=ft.Column(
                            controls=[
                                ft.Divider(height=1, thickness=1, color=ft.Colors.TRANSPARENT),
                                ft.Container(
                                    bgcolor=BG_COLOR, padding=20, border_radius=10,
                                    content=ft.Column(
                                        controls=[
                                            ft.Text("Infos facture", size=14, font_family='PPM', color='grey'),
                                            ft.Row(
                                                controls=[
                                                    ft.Row(
                                                        controls=[self.new_bill_number, self.new_pcc, self.new_person,],
                                                    ),
                                                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                                            ),
                                            ft.Divider(height=10, thickness=1, color=ft.Colors.TRANSPARENT),
                                            ft.Column(
                                                spacing=0, controls=[
                                                    ft.Text("Détails facture", size=14, font_family="PPM", color='grey'),
                                                    ft.Divider(height=1, thickness=1, color=ft.Colors.TRANSPARENT)
                                                ]
                                            ),
                                            ft.Row(
                                                controls=[
                                                    ft.Row(
                                                        controls=[
                                                            self.new_product, self.new_qte_com, self.new_qte_liv,
                                                        ]
                                                    ),
                                                    MyButton("Ajouter", click=self.add_new_item, my_width=None, my_icon=ft.Icons.ADD)
                                                ],
                                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                                            ),
                                        ]
                                    )
                                ),
                                ft.ListView(
                                    expand=True, controls=[self.product_table]
                                ),
                                ft.Row(
                                    controls=[
                                        MyButton("Enregistrer", click=self.create_facture, my_width=None, my_icon=ft.Icons.SAVE)
                                    ],
                                    alignment=ft.MainAxisAlignment.END
                                )
                            ]
                        )
                    )
                )
            ]
            
            self.cp.show_container(self.cp.new_bill_container)
            self.cp.page.update()
        
        elif self.mvt_type.value == "2":
            pass
        
        else:
            pass
                   
    def close_new_facture_window(self, e):
        for widget in (self.new_bill_number, self.new_pcc):
            widget.value = None
        
        for widget in (self.new_qte_com, self.new_qte_liv):
            widget.value = "0"
        
        for widget in (self.new_person, self.new_product):
            widget.valkue = None
        
        self.panier.clear()
        self.product_table.rows.clear()
        
        self.cp.hide_container(self.cp.new_bill_container)
        self.cp.page.update()
    
    def open_type_facture_container(self, e):
        self.cp.facture_type_form.controls = [
            ft.Container(
                padding=20,
                border=ft.border.only(bottom=ft.BorderSide(1, "#e0e0e0")),
                content=ft.Row(
                    controls=[
                        ft.Row(
                            controls=[
                                # ft.Image(src="icons/forklift-gold.svg", width=28, height=28),
                                ft.Text(f"Type d'achat", size=24, font_family="PEB"),
                            ],
                            spacing=10
                        ),
                        ft.Container(
                            content=ft.Image(src=resource_path("assets/icons/x.svg"), width=16, height=16),
                            on_click=self.close_type_facture_container, bgcolor=BG_COLOR
                        )
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                ),
            ),
            ft.Container(
                padding=ft.padding.only(left=20, right=20, bottom=20),
                expand=True,
                content=ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Divider(height=1, color=ft.Colors.TRANSPARENT),
                            self.mvt_type,
                            self.valid_choice
                        ]
                    )
                )
            )
        ]
        self.cp.show_container(self.cp.type_facture_container)
        self.cp.page.update()  
    
    def close_type_facture_container(self, e):
        self.mvt_type.value = "1"
        self.cp.hide_container(self.cp.type_facture_container)
        self.cp.page.update()
    
    def add_new_item(self, e):
        
        if self.new_product.value != "" and self.new_qte_com.value != "0":
            if self.new_qte_com.value is not None or self.new_qte_liv.value is not None:
                self.panier.append(
                    {
                        "id produit": self.new_product.value,
                        # "produit_nom": self.new_product.get_item(self.new_product.value).text,
                        "nom produit": self.cp.page.db.get_product_name_by_id(self.new_product.value),
                        "qté commandée": int(self.new_qte_com.value),
                        "qté livrée": int(self.new_qte_liv.value)
                    }
                )
                self.product_table.rows.clear()
                self.product_table.data = self.panier
                
                for item in self.panier:
                    self.product_table.rows.append(
                        ft.DataRow(
                            cells=[
                                ft.DataCell(ft.Text(item['nom produit'])),
                                ft.DataCell(ft.Text(item['qté commandée'])),
                                ft.DataCell(ft.Text(item['qté livrée'])),
                                ft.DataCell(ft.Text(f"{item['qté commandée'] - item['qté livrée']}"))
                            ]
                        )
                    ) 
                
                self.new_qte_com.value = "0"
                self.new_qte_liv.value = "0"
                self.new_product.value = None
                self.cp.page.update() 
            
            else:
                self.cp.show_alert(
                "quantités obligatoires", ft.Icons.INFO_OUTLINE, ft.Colors.RED
            )  
            self.cp.page.update()
        
        else:
            self.cp.show_alert(
                "Produit et quantité obligatoires", ft.Icons.INFO_OUTLINE, ft.Colors.RED
            )  
            self.cp.page.update()

    def create_facture(self, e):
        if self.new_person.value:
            # Vérifications préliminaires
            if len(self.panier) == 0:
                self.cp.show_alert(
                    "Ajouter au moins un produit à la facture", ft.Icons.INFO_OUTLINE_ROUNDED, "red"
                )
                self.cp.page.update()
                return

            # Vérifier que les champs obligatoires sont remplis
            if not self.new_bill_number.value or not self.new_pcc.value:
                self.cp.show_alert(
                    "Numéro et produit claim code facture exigés", ft.Icons.INFO_OUTLINE_ROUNDED, "red"
                )
                self.cp.page.update()
                return

            # Vérifier l'unicité du numéro et du claim code
            factures_numbers = self.cp.page.db.all_numero_factures()
            if self.new_bill_number.value in factures_numbers[0] or self.new_pcc.value in factures_numbers[1]:
                self.cp.show_alert(
                    "facture ou claim code existants", ft.Icons.INFO_OUTLINE_ROUNDED, "red"
                )
                self.cp.page.update()
                return

            # Étape 1 : Vérifier les stocks pour chaque produit du panier
            produits_insuffisants = []
            for product in self.panier:
                produit_id = product['id produit']
                qte_livree = product['qté livrée']
                stock_actuel = self.cp.page.db.find_stock_by_id(produit_id)
                if stock_actuel < qte_livree:
                    # Récupérer le nom du produit (supposons qu'il est dans le panier)
                    nom_produit = product.get('nom', f"ID {produit_id}")
                    produits_insuffisants.append(f"{nom_produit} : stock {stock_actuel}, besoin {qte_livree}")

            if produits_insuffisants:
                msg = "Stock insuffisant pour les produits suivants :\n" + "\n".join(produits_insuffisants)
                self.cp.show_alert(msg, ft.Icons.ERROR, ft.Colors.RED)
                self.cp.page.update()
                return

            # Étape 2 : Tout est OK, création de la facture
            today = str(datetime.date.today())
            self.cp.page.db.create_facture(
                numero=self.new_bill_number.value,
                numero_cc=self.new_pcc.value,
                date=today,
                person_id=self.new_person.value,
            )

            last_facture_id = self.cp.page.db.get_last_facture_id()

            # Étape 3 : Création des détails et mise à jour des stocks
            for product in self.panier:
                self.cp.page.db.create_detail_facture(
                    facture_id=last_facture_id,
                    produit_id=product['id produit'],
                    qte_commandee=product['qté commandée'],
                    qte_livree=product['qté livrée']
                )

                ancien_stock = self.cp.page.db.find_stock_by_id(product['id produit'])
                nouveau_stock = ancien_stock - product['qté livrée']
                self.cp.page.db.update_stock_by_id(new_qte=nouveau_stock, product_id=product['id produit'])

            # Réinitialisation
            self.panier.clear()
            self.product_table.rows.clear()
            self.new_qte_com.value = "0"
            self.new_qte_liv.value = "0"
            self.new_product.value = None
            self.new_person.value = None
            self.new_bill_number.value = None
            self.new_pcc.value = None

            self.load_datas()
            self.cp.show_alert("Facture validée", ft.Icons.CHECK_CIRCLE, ft.Colors.LIGHT_GREEN)
            self.cp.page.update()

        else:
            self.cp.show_alert("Nom de la personne obligatoire", ft.Icons.INFO, ft.Colors.RED)
            self.cp.page.update()

    def close_facture_details(self, e):
        self.cp.hide_container(self.cp.facture_details_container)
        self.cp.page.update()
        
    def open_facture_details(self, e):
        data = e.control.data
        self.sold_button.data = data

        # on requete pour avoir les details de la facture
        details_facture_selected = self.cp.page.db.get_facture_details_by_id(data['id'])
        
        # on attribueles valeurs aux objets visuels
        self.see_bill_number.value = data['numero']
        self.see_pcc.value = data['numero_cc']
        self.see_date.value = data['date']
        self.see_person.value = data['nom']     
        self.see_nb_lines.value = f"{len(details_facture_selected)} ligne(s)"
        
        # on vide la table des détails
        self.details_table.rows.clear()
        
        # Variable pour stocker le nombre de prosuits restants à solder
        total_restants = 0  
        
        # on intere sur chaque ligne des details de la facture
        for detail in details_facture_selected:   
            
            # on incremente le total restant 
            total_restants += detail['qte_restante']
            total_restants += detail['qte_restante']

            # on remplit la table des details de facture
            self.details_table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(detail['nom_produit'])),
                        ft.DataCell(ft.Text(detail['qte_commandee'])),
                        ft.DataCell(ft.Text(detail['qte_livree'])),
                        ft.DataCell(ft.Text(detail['qte_restante']))
                    ]
                )
            )
        
        self.see_total_restants.value = f"{total_restants} Produits restants"

        if self.see_pcc.value == "" or self.see_pcc.value is None or self.see_bill_number.value == "" or self.see_bill_number is None:
            self.edit_button.visible = True

        else:
            self.edit_button.visible = False

        # En fonction du statut de la facture on met des couleurs
        if total_restants == 0:
            color = ft.Colors.GREEN_300
            bgcolor = ft.Colors.GREEN_50
            icone = ft.Icons.CHECK
            self.sold_button.visible = False # on masque le bouton solder facture
            self.statut_facture.value = "Soldée"
            self.statut_facture.color = ft.Colors.GREEN_300
            
        else:
            color = ft.Colors.RED_300
            bgcolor = ft.Colors.RED_50
            icone = ft.Icons.DO_NOT_DISTURB
            self.sold_button.visible = True # On affiche le bouton solder facture
            self.statut_facture.value = "Non soldée"
            self.statut_facture.color = ft.Colors.RED_300
        
        #on remplit le formulaire qui va s'afficher
        self.cp.form_facture_details.controls = [
            ft.Container(
                padding=20,
                border=ft.border.only(bottom=ft.BorderSide(1, "#e0e0e0")),
                content=ft.Row(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Text(f"Détails facture", size=24, font_family="PEB"),
                            ],
                            spacing=10
                        ),
                        ft.Container(
                            content=ft.Image(resource_path("assets/icons/x.svg"), width=20, height=20),
                            on_click=self.close_facture_details,
                        )
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                ),
            ),
            ft.Container(
                padding=ft.padding.only(left=20, right=20, bottom=20),
                expand=True,
                content=ft.Column(
                    controls=[
                        ft.Container(
                            bgcolor=BG_COLOR, border_radius=10, padding=20,
                            content=ft.Column(
                                controls=[
                                    ft.Row(
                                        controls=[
                                            self.see_bill_number, self.see_pcc, 
                                        ]
                                    ),
                                    ft.Row(
                                        controls=[
                                            ft.Container(
                                                border_radius=8, padding=ft.padding.only(5, 10, 5, 10),
                                                bgcolor=bgcolor,
                                                content=ft.Row(
                                                    controls=[
                                                        ft.Icon(icone, color=color, size=18),
                                                        self.statut_facture
                                                    ]
                                                )
                                            ),
                                            self.see_date, self.see_person
                                        ]
                                    ),
                                ]
                            )
                        ),
                        ft.Divider(height=10, thickness=1, color=ft.Colors.TRANSPARENT),
                        ft.Row(
                            controls=[
                                ft.Text("Détails facture", size=16, font_family="PEB", color="red"),
                                ft.Row(
                                    controls=[
                                        self.see_nb_lines,
                                        ft.VerticalDivider(width=20, color=ft.Colors.TRANSPARENT),
                                        self.see_total_restants,
                                        ft.VerticalDivider(width=20, color=ft.Colors.TRANSPARENT),
                                        self.see_status
                                    ]
                                )
                            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                        ),
                        ft.Divider(height=3, thickness=1, color=ft.Colors.TRANSPARENT),
                        ft.ListView(
                            expand=True, controls=[self.details_table]
                        ),
                        ft.Row(
                            controls=[
                                self.edit_button, self.sold_button
                            ], alignment=ft.MainAxisAlignment.END
                        )
                    ]
                )
            )
        ]
        self.cp.show_container(self.cp.facture_details_container)
        self.cp.page.update()

    def solder_une_facture(self, e):
        facture_id = e.control.data['id']
        details_facture_selected = self.cp.page.db.get_facture_details_by_id(facture_id)

        # Étape 1 : Vérification des stocks pour chaque ligne avec reste > 0
        produits_a_solder = []
        erreurs = []

        for row in details_facture_selected:
            qte_restante = row['qte_restante']
            if qte_restante > 0:
                produit_id = row['produit_id']
                stock_actuel = self.cp.page.db.find_stock_by_id(produit_id)

                if stock_actuel < qte_restante:
                    erreurs.append(
                        f"Stock insuffisant pour {row['nom_produit']} : besoin de {qte_restante}, disponible {stock_actuel}")
                else:
                    produits_a_solder.append({
                        'detail_id': row['id'],
                        'produit_id': produit_id,
                        'qte_restante': qte_restante,
                        'nouvelle_qte_livree': row['qte_livree'] + qte_restante
                    })

        # Si des erreurs, on affiche et on annule
        if erreurs:
            self.cp.show_alert("\n".join(erreurs), ft.Icons.ERROR, ft.Colors.RED)
            return

        if not produits_a_solder:
            self.cp.show_alert("Aucune quantité restante à solder", ft.Icons.WARNING, ft.Colors.ORANGE)
            return

        # Étape 2 : Tout est valide, on effectue les mises à jour
        for prod in produits_a_solder:
            # Mettre à jour la ligne de détail (quantité livrée)
            self.cp.page.db.update_qte_liv(prod['nouvelle_qte_livree'], prod['detail_id'])

            # Mettre à jour le stock
            stock_actuel = self.cp.page.db.find_stock_by_id(prod['produit_id'])
            nouveau_stock = stock_actuel - prod['qte_restante']
            self.cp.page.db.update_stock_by_id(nouveau_stock, prod['produit_id'])

        # Mise à jour du statut de la facture
        self.cp.page.db.update_status_facture("Soldée", facture_id)

        self.cp.show_alert("Facture soldée avec succès", ft.Icons.CHECK_CIRCLE, ft.Colors.LIGHT_GREEN)
        self.cp.hide_container(self.cp.facture_details_container)
        self.load_datas()
        self.cp.page.update()
        
    def open_edit_facture_container(self, e):
        self.edit_facture_id = e.control.data['id']
        self.edit_claim_code.value = e.control.data['numero_cc']
        self.edit_facture_number.value = e.control.data['numero']   
        self.edit_person.value = e.control.data['nom']  
        
        details_facture_selected = self.cp.page.db.get_facture_details_by_id(e.control.data['id'])
        self.edit_product_table.rows.clear()
        
        total_restants = 0  
        # on intere sur chaque ligne des details de la facture
        for detail in details_facture_selected:   
            
            total_restants += detail['qte_restante']
            # on remplit la table des details de facture
            self.edit_product_table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(detail['nom_produit'])),
                        ft.DataCell(ft.Text(detail['qte_commandee'])),
                        ft.DataCell(
                            ActionButton(resource_path("assets/icons/trash-16.svg"), detail, self.delete_ligne)
                        ),
                    ]
                )
            )
        
        if total_restants == 0:
            self.cp.show_alert("Facture soldée, aucune modification possible", ft.Icons.INFO_OUTLINE, ft.Colors.BLUE)
        
        else:
            self.cp.form_edit_facture.controls = [
                ft.Container(
                    padding=20,
                    border=ft.border.only(bottom=ft.BorderSide(1, "#e0e0e0")),
                    content=ft.Row(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Text(f"Modifier facture", size=24, font_family="PEB"),
                                ],
                                spacing=10
                            ),
                            ft.Container(
                                content=ft.Image(resource_path("assets/icons/x.svg"), width=20, height=20),
                                on_click=self.close_edit_facture_container,
                            )
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                    ),
                ),
                ft.Container(
                    padding=ft.padding.only(left=20, right=20, bottom=20),
                    expand=True,
                    content=ft.Column(
                        controls=[
                            ft.Divider(height=1, color=ft.Colors.TRANSPARENT),
                            ft.Container(
                                bgcolor=BG_COLOR, border_radius=10, padding=20,
                                content=ft.Column(
                                    controls=[
                                        ft.Text("Infos facture", size=14, font_family='PPM', color='grey'),
                                        ft.Row(
                                            controls=[
                                                self.edit_facture_number, self.edit_claim_code, self.edit_person
                                            ]
                                        ),
                                        ft.Divider(height=3, color=ft.Colors.TRANSPARENT),
                                        ft.Text("Ajouter un produit", size=14, font_family='PPM', color='grey'),
                                        ft.Row(
                                            controls=[
                                                ft.Row([self.edit_product, self.edit_qte_com]),
                                                MyButton("Ajouter", click=self.ajouter_ligne, my_width=None, my_icon=ft.Icons.ADD)
                                            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                                        ),
                                    ]
                                )
                            ),
                            ft.Divider(height=3, color=ft.Colors.TRANSPARENT),
                            ft.ListView(
                                expand=True, controls=[self.edit_product_table]
                            ),                       
                            ft.Row(
                                controls=[
                                    MyButton("Enregistrer", click=self.close_edit_facture_container, my_width=None, my_icon=ft.Icons.SAVE),
                                ],
                                alignment=ft.MainAxisAlignment.END
                            )
                        ]
                    )
                )
            ]
            
            self.cp.show_container(self.cp.edit_facture_container)
            
        self.cp.page.update()
    
    def close_edit_facture_container(self, e):
        self.edit_claim_code.value = None
        self.edit_facture_number.value = None   
        self.edit_person.value = None  
        self.edit_product.value = None
        self.edit_qte_com.value = "0"
        self.edit_product_table.rows.clear()
        
        self.cp.hide_container(self.cp.edit_facture_container)
        self.cp.page.update()
    
    def delete_ligne(self, e):
        for key in e.control.data.keys():
            print(key, e.control.data[key])
        
        self.cp.page.db.delete_detail_by_id(e.control.data['id'])
        self.edit_product_table.rows.clear()    
        
        details_facture_selected = self.cp.page.db.get_facture_details_by_id(self.edit_facture_id)  
        
        for detail in details_facture_selected:
            self.edit_product_table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(detail['nom_produit'])),
                        ft.DataCell(ft.Text(detail['qte_commandee'])),
                        ft.DataCell(
                            ActionButton(resource_path("assets/icons/trash-16.svg"), detail, self.delete_ligne)
                        )
                    ]
                )
            )
        
        self.cp.show_alert("Ligne supprimée", ft.Icons.CHECK_CIRCLE, ft.Colors.LIGHT_GREEN)
        self.cp.page.update()
    
    def ajouter_ligne(self, e):
        self.cp.page.db.create_detail_facture(
            facture_id=self.edit_facture_id, 
            produit_id=self.edit_product.value, 
            qte_commandee=int(self.edit_qte_com.value),
            qte_livree=0
        )
        self.cp.show_alert("Ligne ajoutée", ft.Icons.CHECK_CIRCLE, ft.Colors.LIGHT_GREEN)
        
        self.edit_product_table.rows.clear()    
        details_facture_selected = self.cp.page.db.get_facture_details_by_id(self.edit_facture_id)  
        
        for detail in details_facture_selected:
            self.edit_product_table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(detail['nom_produit'])),
                        ft.DataCell(ft.Text(detail['qte_commandee'])),
                        ft.DataCell(
                            ActionButton(resource_path("assets/icons/trash-16.svg"), detail, self.delete_ligne)
                        )
                    ]
                )
            )
        
        self.cp.page.update()

    def edit_facture_infos(self, e):
        self.cp.page.db.update_facture_number(
            self.see_bill_number.value.strip(), self.see_pcc.value.strip(), self.edit_facture_id
        )
        self.cp.show_alert("infos modifiées", ft.Icons.CHECK_CIRCLE, ft.Colors.LIGHT_GREEN)
        self.close_edit_facture_container(e)
        self.cp.page.update()

    def open_partial_facture_container(self, e):
        self.edit_facture_id = e.control.data['id']
        self.partial_pcc.value = e.control.data['numero_cc']
        self.partial_bill_number.value = e.control.data['numero']
        self.partial_person.value = e.control.data['nom']

        details_facture_selected = self.cp.page.db.get_facture_details_by_id(e.control.data['id'])
        self.partial_details.controls.clear()

        for detail in details_facture_selected:
            self.partial_details.controls.append(
                ft.Container(
                    bgcolor=BG_COLOR, padding=20, border_radius=10,
                    data=detail,
                    content=ft.Row(
                        controls=[
                            ft.TextField(
                                **login_style,
                                value=detail['nom_produit'], width=300, disabled=True
                            ),
                            ft.Row(
                                controls=[
                                    ft.TextField(
                                        **login_style, disabled=True, label="qté com", width=70,
                                        value=str(detail["qte_commandee"]), text_align=ft.TextAlign.RIGHT,
                                        input_filter=ft.NumbersOnlyInputFilter()
                                    ),
                                    ft.TextField(
                                        **login_style, label="déjà livrée", width=70,
                                        value=str(detail['qte_livree']), text_align=ft.TextAlign.RIGHT,
                                        input_filter=ft.NumbersOnlyInputFilter(), disabled=True,
                                    ),
                                    ft.TextField(
                                        **login_style, label="Nouv. soldé", width=70,
                                        text_align=ft.TextAlign.RIGHT,
                                        input_filter=ft.NumbersOnlyInputFilter(), value="0"
                                    )
                                ]
                            )
                        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                    )
                )
            )

        self.cp.form_partial_facture.controls = [
                ft.Container(
                    padding=20,
                    border=ft.border.only(bottom=ft.BorderSide(1, "#e0e0e0")),
                    content=ft.Row(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Text("Solde partiel", size=24, font_family="PEB"),
                                ],
                                spacing=10
                            ),
                            ft.Container(
                                content=ft.Image(resource_path("assets/icons/x.svg"), width=20, height=20),
                                on_click=lambda e: self.cp.hide_container(self.cp.partial_facture_container),
                            )
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                    ),
                ),
                ft.Container(
                    padding=ft.padding.only(left=20, right=20, bottom=20),
                    expand=True,
                    content=ft.Column(
                       controls=[
                           ft.Container(
                               content=ft.Column(
                                   controls=[
                                       ft.Row(
                                           controls=[self.partial_bill_number, self.partial_pcc, self.partial_person]
                                       )
                                   ]
                               ),
                               bgcolor=BG_COLOR, padding=20, border_radius=10,
                           ),
                           ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
                           ft.Text("Produits de la facture", size=16, font_family="PEB"),
                           self.partial_details,
                           ft.Container(
                               padding=20, border_radius=10,
                               content=ft.Row(
                                   controls=[
                                       MyButton(
                                           "valider service", None , None , self.valider_partiel
                                       )
                                   ], alignment=ft.MainAxisAlignment.END
                               )
                           )
                       ]
                    )
                )
            ]

        self.cp.show_container(self.cp.partial_facture_container)
        self.cp.page.update()

    def valider_partiel(self, e):
        # Étape 1 : Récupérer et valider toutes les saisies
        produits_a_livrer = []
        erreurs = []

        for item in self.partial_details.controls:
            # Récupérer les données
            detail_id = item.data['id']
            produit_nom = item.data['nom_produit']
            qte_commandee = int(item.data['qte_commandee'])
            qte_livree_actuelle = int(item.content.controls[1].controls[1].value)  # "déjà livrée"
            new_value_str = item.content.controls[1].controls[2].value  # "Nouv. soldé"

            # Ignorer les champs vides
            if new_value_str is None or new_value_str.strip() == "":
                continue

            try:
                new_qte = int(new_value_str)
            except ValueError:
                erreurs.append(f"Quantité invalide pour {produit_nom}")
                continue

            if new_qte < 0:
                erreurs.append(f"Quantité négative pour {produit_nom}")
                continue

            if new_qte == 0:
                continue  # rien à livrer

            # Vérifier que la nouvelle quantité totale livrée ne dépasse pas la commandée
            nouvelle_qte_livree = qte_livree_actuelle + new_qte
            if nouvelle_qte_livree > qte_commandee:
                erreurs.append(
                    f"Pour {produit_nom}, la quantité totale livrée ({nouvelle_qte_livree}) dépasse la commandée ({qte_commandee})")
                continue

            # Vérifier le stock disponible
            stock_actuel = self.cp.page.db.find_stock_by_id(item.data['produit_id'])
            if new_qte > stock_actuel:
                erreurs.append(f"Stock insuffisant pour {produit_nom} : besoin de {new_qte}, disponible {stock_actuel}")
                continue

            # Tout est valide, on stocke les infos pour mise à jour
            produits_a_livrer.append({
                'detail_id': detail_id,
                'produit_id': item.data['produit_id'],
                'new_qte': new_qte,
                'ancienne_livree': qte_livree_actuelle,
                'qte_commandee': qte_commandee
            })

        # Si des erreurs, on les affiche et on annule
        if erreurs:
            self.cp.show_alert("\n".join(erreurs), ft.Icons.ERROR, ft.Colors.RED)
            return

        # Si aucun produit à livrer (tous les champs sont vides ou 0)
        if not produits_a_livrer:
            self.cp.show_alert("Aucune nouvelle quantité à livrer", ft.Icons.WARNING, ft.Colors.ORANGE)
            return

        # Étape 2 : Tout est valide, on effectue les mises à jour
        for prod in produits_a_livrer:
            # Mettre à jour la quantité livrée dans la ligne de facture
            nouvelle_qte_totale = prod['ancienne_livree'] + prod['new_qte']
            self.cp.page.db.update_qte_liv(nouvelle_qte_totale, prod['detail_id'])

            # Mettre à jour le stock
            stock_actuel = self.cp.page.db.find_stock_by_id(prod['produit_id'])
            nouveau_stock = stock_actuel - prod['new_qte']
            self.cp.page.db.update_stock_by_id(nouveau_stock, prod['produit_id'])

        # Réinitialiser les champs "Nouv. soldé" à 0
        for item in self.partial_details.controls:
            item.content.controls[1].controls[2].value = "0"

        self.cp.hide_container(self.cp.partial_facture_container)
        self.cp.show_alert("Livraison partielle validée avec succès", ft.Icons.CHECK_CIRCLE, ft.Colors.LIGHT_GREEN)
        self.cp.page.update()


