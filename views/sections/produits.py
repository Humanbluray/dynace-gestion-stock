import flet as ft  
from styles import login_style, datatable_style, drop_style, input_style
from components.components import MyButton, ActionButton
from utils import resource_path, BG_COLOR


class Produits(ft.Container):
    def __init__(self, cp: object):
        super().__init__(
            expand=True, padding=20
        )
        self.cp = cp
        
        # widgets
        self.search_field = ft.TextField(
            **login_style,
            hint_text="Checher", width=200
        )
        self.table = ft.DataTable(
            **datatable_style,
            columns=[
                ft.DataColumn(ft.Text("")),
                ft.DataColumn(ft.Row([ft.Text("N°")])),
                ft.DataColumn(ft.Row([ft.Text("Nom produit")])),
                ft.DataColumn(ft.Row([ft.Text("Stock actuel")])),
                ft.DataColumn(ft.Row([ft.Text("réservés")])),
                ft.DataColumn(ft.Row([ft.Text("Stock après solde")])),
                ft.DataColumn(ft.Row([ft.Text("Actions")])),
            ]
        )
        self.add_button = MyButton("Nouveau produit", "add", None, self.open_new_produit_container)
        
        # new _produit
        self.new_produit = ft.TextField(
            **input_style, label="Nom du produit", capitalization=ft.TextCapitalization.CHARACTERS, expand=True
        )
        self.new_stock_alerte = ft.TextField(
            **input_style, label="Stock alerte", width=150, text_align=ft.TextAlign.RIGHT,
            input_filter=ft.NumbersOnlyInputFilter()
        )
        self.new_stock_depart = ft.TextField(
            **input_style, value="0", text_align=ft.TextAlign.RIGHT, width=150, label="Stock départ",
            disabled=True
        )
        
        # Nouvelle entrée
        self.produit_entry = ft.Dropdown(
            **drop_style, width=250, label="produit", 
        ) 
        self.qte_entry = ft.TextField(
            **input_style, width=120, label="Qté", input_filter=ft.NumbersOnlyInputFilter(), 
            text_align=ft.TextAlign.RIGHT
        )
        self.entry_table = ft.DataTable(
            **datatable_style,
            columns=[
                ft.DataColumn(ft.Row([ft.Text("produit")])),
                ft.DataColumn(ft.Row([ft.Text("Qté")])),
                ft.DataColumn(ft.Row([ft.Text("Supprimer")]))
            ]
        )
        self.liste_produits_entres: list = []
        
        # Main Layout
        self.content = ft.Column(
            expand=True,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Column(
                            controls=[
                                ft.Text("Gestion des produits", size=24, font_family="PEB"),
                                ft.Text(
                                    "Visualisez les stocks et les réservations", 
                                    size=14, color='grey', font_family='PPM'
                                )
                            ], spacing=0
                        ),
                    ]
                ),
                ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
                ft.Row(
                    controls=[
                        self.add_button,
                        MyButton(
                            "Nouvelle entrée", "add", None, self.open_new_entry_container
                        ),
                        MyButton(
                            "Sortie directe", "add", None, self.open_new_exit_container
                        )
                    ], alignment=ft.MainAxisAlignment.END
                ),
                ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
                ft.ListView(
                    expand=True, controls=[self.table]
                ),
                ft.Divider(height=5, color=ft.Colors.TRANSPARENT),
                ft.Row(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.CIRCLE, size=16, color=ft.Colors.GREEN_600),
                                ft.Text("Bon niveau", size=16, font_family="PPM", color='grey')
                            ]
                        ),
                        ft.Text("|", size=16, font_family="PPL", color='grey'),
                        ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.CIRCLE, size=16, color=ft.Colors.AMBER_600),
                                ft.Text("A surveiller", size=16, font_family="PPM", color='grey')
                            ]
                        ),
                        ft.Text("|", size=16, font_family="PPL", color='grey'),
                        ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.CIRCLE, size=16, color=ft.Colors.RED_600),
                                ft.Text("Stock faible", size=16, font_family="PPM", color='grey')
                            ]
                        ),
                        ft.Text("|", size=16, font_family="PPL", color='grey'),
                    ],
                    alignment=ft.MainAxisAlignment.END,
                    spacing=20
                )
            ]
        )

        # Widgets de la sortie
        self.sortie_produits_drop = ft.Dropdown(
            **drop_style, expand=True
        )
        self.sd_qte = ft.TextField(
            **login_style, width=100, label="Qté", text_align=ft.TextAlign.RIGHT
        )



        self.load_lists()
        self.load_datas()
    
    def load_lists(self):
        products = self.cp.page.db.get_products_list()
        
        for produit in products:
            self.produit_entry.options.append(
                ft.dropdown.Option(text=produit['nom'], key=produit['id'])
            )
            
            self.liste_produits_entres.append(
                {
                    'produit_id': produit['id'],
                    'produit_nom': produit['nom'],
                    'qte_entree': 0
                }
            )
            if produit['id'] not in [1, 2, 3, 4, 5, 6, 15, 7, 11]:
                self.sortie_produits_drop.options.append(
                    ft.dropdown.Option(text=produit['nom'], key=produit['id'])
                )
    
    def load_datas(self):
        datas = self.cp.page.db.get_products_with_remaining_qte()
        
        self.table.rows.clear()
        
        for data in datas:
            
            seuil = data['stock_alerte'] + 50
            
            if data['stock'] >= seuil:
                color = ft.Colors.GREEN_600
                bgcolor = ft.Colors.GREEN_600
            
            elif data['stock_alerte'] <= data['stock'] < seuil:
                color = ft.Colors.AMBER_600
                bgcolor = ft.Colors.AMBER_600
                
            else:
                color = ft.Colors.RED_600
                bgcolor = ft.Colors.RED_600

            self.table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(
                            ft.Container(
                                bgcolor=bgcolor, border=ft.border.all(1, color),
                                width=16, shape=ft.BoxShape.CIRCLE
                            )
                        ),
                        ft.DataCell(ft.Text(data['produit_id'])),
                        ft.DataCell(ft.Text(data['produit_nom'])),
                        ft.DataCell(ft.Text(data['stock'])),
                        ft.DataCell(ft.Text(data['total_qte_restante'])),
                        ft.DataCell(ft.Text(f"{data['stock'] - data['total_qte_restante']}")),
                        ft.DataCell(
                            ActionButton(
                                resource_path("assets/icons/pencil-line.svg"), data, None
                            )
                        )
                    ]
                )
            )
        
    def filtrer_datas(self):
        datas = self.cp.page.db.get_products_with_remaining_qte()
        
        research = self.search_field.value if self.search_field.value is not None else ""
        filtered_datas = list(filter(lambda p: research in p['produit_nom'], datas))
        self.table.rows.clear()
        
        for data in filtered_datas:
            seuil = data['stock_alerte'] + 20
            
            if data['stock'] >= seuil:
                color = ft.Colors.GREEN_900
                bgcolor = ft.Colors.GREEN_200
            
            elif data['stock_alerte'] <= data['stock'] < seuil:
                color = ft.Colors.AMBER_900
                bgcolor = ft.Colors.AMBER_200
                
            else:
                color = ft.Colors.RED_900
                bgcolor = ft.Colors.RED_200
                
            self.table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(
                            ft.Container(
                                bgcolor=bgcolor, border=ft.border.all(1, color),
                                width=16, shape=ft.BoxShape.CIRCLE
                            )
                        ),
                        ft.DataCell(ft.Text(data['produit_id'])),
                        ft.DataCell(ft.Text(data['produit_nom'])),
                        ft.DataCell(ft.Text(data['stock'])),
                        ft.DataCell(ft.Text(data['total_qte_restante'])),
                        ft.DataCell(ft.Text(f"{data['stock'] - data['total_qte_restante']}")),
                        ft.DataCell(
                            ActionButton(
                                resource_path("assets/icons/pencil-line.svg"), data, None
                            )
                        )
                    ]
                )
            )
        
        self.cp.page.update()
        
    def open_new_produit_container(self, e):
        self.cp.form_new_produit.controls.clear()
        
        self.cp.form_new_produit.controls = [
                ft.Container(
                    padding=20,
                    border=ft.border.only(bottom=ft.BorderSide(1, "#e0e0e0")),
                    content=ft.Row(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Text(f"Nouveau produit", size=24, font_family="PEB"),
                                ],
                                spacing=10
                            ),
                            ft.Container(
                                content=ft.Image(src=resource_path("assets/icons/x.svg"), width=20, height=20),
                                on_click=self.close_new_produit_container, bgcolor="#f0f0f6"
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
                            ft.Text("Informations du produit", size=16, font_family="PPM"),
                            ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
                            self.new_produit,
                            ft.Row(
                                controls=[self.new_stock_alerte, self.new_stock_depart]
                            ),
                            MyButton(
                                "Valider", "check", None, self.create_produit
                            )
                        ]
                    )
                )
            ]
        
        self.cp.show_container(self.cp.new_produit_container)
        self.cp.page.update()
    
    def close_new_produit_container(self, e):
        self.cp.hide_container(self.cp.new_produit_container)
        self.cp.page.update()
    
    def create_produit(self, e):
        nom = self.new_produit.value if self.new_produit.value is not None else ""
        stock_alerte = int(self.new_stock_alerte.value) if self.new_stock_alerte.value is not None else 0
        
        if nom != "":
            self.cp.page.db.create_produit(nom, stock_alerte)
            self.cp.show_alert(
                "Produit ajouté", ft.Icons.CHECK_CIRCLE, ft.Colors.LIGHT_GREEN
            )
            
            self.new_produit.value = None
            self.new_stock_alerte.value = None
            self.load_datas()
            self.cp.page.update()
    
    def open_new_entry_container(self, e):
        self.cp.form_new_entry.controls.clear()
        
        self.cp.form_new_entry.controls = [
            ft.Container(
                padding=20, bgcolor="#f0f0f6",
                border=ft.border.only(bottom=ft.BorderSide(1, "#e0e0e0")),
                content=ft.Row(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Text(f"Nouvelle entrée", size=24, font_family="PEB"),
                            ],
                            spacing=10
                        ),
                        ft.Container(
                            content=ft.Image(src=resource_path("assets/icons/x.svg"), width=20, height=20),
                            on_click=self.close_new_entry_container, bgcolor="#f0f0f6"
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
                        ft.Text("Informations des produits produit", size=16, font_family="PPM"),
                        ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
                        ft.Container(
                            bgcolor=BG_COLOR, padding=20, border_radius=10,
                            content=ft.Row(
                                controls=[
                                    ft.Row(
                                        controls=[
                                            self.produit_entry,
                                            self.qte_entry
                                        ]
                                    ),
                                    MyButton(
                                        "Ajouter", "add", None, self.add_to_list
                                    )
                                ]
                            ),
                        ),
                        ft.Divider(height=5, color=ft.Colors.TRANSPARENT),
                        ft.ListView(
                            expand=True, controls=[self.entry_table]  
                        ),
                        ft.Row(
                            controls=[
                                MyButton(
                                    "Valider entrée", "check", None, self.valider_entree
                                )
                            ], alignment=ft.MainAxisAlignment.END
                        )
                    ]
                )
            )
        ]
        
        self.cp.show_container(self.cp.new_entry_container)
        self.cp.page.update()
    
    def close_new_entry_container(self, e):
        self.entry_table.rows.clear()
        
        for item in self.liste_produits_entres:
            item['qte_restee'] = 0
            
        self.qte_entry.value = "0"
        self.cp.hide_container(self.cp.new_entry_container)
        self.cp.page.update()
    
    def add_to_list(self, e):
        produit_id = int(self.produit_entry.value) if self.produit_entry.value is not None else 0
        qte = int(self.qte_entry.value) if self.qte_entry.value != "" else 0
        
        if produit_id == 0:
            self.cp.show_alert(
                "Nom produit manquant", ft.Icons.INFO_OUTLINE_ROUNDED, ft.Colors.AMBER
            )
        
        elif qte == 0:
            self.cp.show_alert(
                "Qté nulle", ft.Icons.INFO_OUTLINE_ROUNDED, ft.Colors.AMBER
            )
            
        else:
            
            for item in self.liste_produits_entres:
                
                if item['produit_id'] == produit_id:
                    item['qte_entree'] += qte
            
                else:
                    pass
            
            
            self.entry_table.rows.clear()
            
            for item in self.liste_produits_entres:
                if item['qte_entree'] > 0:
                    self.entry_table.rows.append(
                        ft.DataRow(
                            cells=[
                                ft.DataCell(ft.Text(item['produit_nom'])),
                                ft.DataCell(ft.Text(item['qte_entree'])),
                                ft.DataCell(
                                    ActionButton(
                                        resource_path('assets/icons/trash-2.svg'), item, self.remove_to_list
                                    )
                                )
                            ]
                        )
                    )
            
            self.qte_entry.value = "0"
            
        self.cp.page.update()
                
    def remove_to_list(self, e):
        datas = e.control.data
        
        for item in self.liste_produits_entres:
            if item['produit_id'] == datas['produit_id']:
                item['qte_entree'] = 0
        
        print(self.liste_produits_entres)
        
        self.entry_table.rows.clear()
        
        for item in self.liste_produits_entres:
            if item['qte_entree'] > 0:
                self.entry_table.rows.append(
                    ft.DataRow(
                        cells=[
                            ft.DataCell(ft.Text(item['produit_nom'])),
                            ft.DataCell(ft.Text(item['qte_entree'])),
                            ft.DataCell(
                                ActionButton(
                                    resource_path('assets/icons/trash-2.svg'), item, self.remove_to_list
                                )
                            )
                        ]
                    )
                )
        
        self.cp.page.update()     
    
    def valider_entree(self, e):
        if len(self.entry_table.rows) == 0:
            self.cp.show_alert(
                "Tableau vide", ft.Icons.CLOSE, ft.Colors.RED
            )  
        else:
            for item in self.liste_produits_entres:
                if item['qte_entree'] > 0:
                    self.cp.page.db.create_entry(item['produit_id'], item['qte_entree'])
                    
                    ancien_stock = self.cp.page.db.find_stock_by_id(item['produit_id'])
                    nouveau_stock = ancien_stock + item['qte_entree']
                    
                    self.cp.page.db.update_stock_by_id(nouveau_stock, item['produit_id'])
                    
            
            self.cp.show_alert(
                "Nouvelle entrée réussie", ft.Icons.CHECK_CIRCLE, ft.Colors.LIGHT_GREEN
            ) 
            
            self.entry_table.rows.clear()
        
            for item in self.liste_produits_entres:
                item['qte_entree'] = 0
                
            self.qte_entry.value = "0"
            self.cp.hide_container(self.cp.new_entry_container)
            
            self.load_datas()
        
        self.cp.page.update()

    def open_new_exit_container(self, e):
        self.cp.form_new_produit.controls.clear()

        self.cp.form_new_produit.controls = [
            ft.Container(
                padding=20,
                border=ft.border.only(bottom=ft.BorderSide(1, "#e0e0e0")),
                content=ft.Row(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Text(f"Sortie directe", size=24, font_family="PEB"),
                            ],
                            spacing=10
                        ),
                        ft.Container(
                            content=ft.Image(src=resource_path("assets/icons/x.svg"), width=20, height=20),
                            on_click=self.close_new_produit_container, bgcolor="#f0f0f6"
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
                        ft.Text(
                            "Cette fenêtre est destinée aux produits qui sortent directement sans facture",
                            font_family='PPM', color='grey', size=13
                        ),
                        ft.Divider(height=5, color=ft.Colors.TRANSPARENT),
                        self.sortie_produits_drop,
                        self.sd_qte,
                        MyButton(
                            "Valider", "check", None, self.valider_sortie_directe
                        )
                    ]
                )
            )
        ]

        self.cp.show_container(self.cp.new_produit_container)
        self.cp.page.update()

    def valider_sortie_directe(self, e):
        qte = int(self.sd_qte.value) if self.sd_qte.value else 0

        if qte == 0:
            self.cp.show_alert(
                "Quantité nulle", ft.Icons.INFO, ft.Colors.RED
            )
            self.cp.page.update()
        else:
            produit_id = self.sortie_produits_drop.value
            stock_produit = self.cp.page.db.find_stock_by_id(produit_id)

            if self.sortie_produits_drop.value:
                if qte > stock_produit:
                    self.cp.show_alert(
                        f"Opération impossible: qté demandée {qte} | qté en stock: {stock_produit}",
                        ft.Icons.INFO, ft.Colors.RED
                    )
                    self.cp.page.update()
                else:
                    nouveau_stock = stock_produit - qte
                    self.cp.page.db.update_stock_by_id(new_qte=nouveau_stock, product_id=produit_id)
                    self.cp.show_alert(
                        f"Sortie validée",
                        ft.Icons.CHECK_CIRCLE, ft.Colors.LIGHT_GREEN
                    )
                    self.load_datas()
                    self.sd_qte.value = "0"
                    self.sortie_produits_drop.value = ""
                    self.cp.hide_container(self.cp.new_produit_container)
                    self.cp.page.update()
            else:
                self.cp.show_alert(
                    f"Pas de produit sélectionné",
                    ft.Icons.INFO, ft.Colors.RED
                )
                     
    
        
        
        