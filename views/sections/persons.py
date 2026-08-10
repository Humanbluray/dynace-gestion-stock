import flet as ft
from styles import datatable_style, input_style, login_style
from components.components import MyButton, ActionButton
from utils import MAIN_COLOR, BG_COLOR
from utils import resource_path
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT


class Personnes(ft.Container):
    def __init__(self, cp: object):
        super().__init__(
            expand=True, padding=20
        )
        self.cp = cp
        
        # Champ de recherche
        self.search_field = ft.TextField(
            **login_style, 
            hint_text="Rechercher par nom ou téléphone", 
            width=400, 
            prefix_icon=ft.Icons.SEARCH,
            on_change=self.filtrer_personnes, capitalization=ft.TextCapitalization.CHARACTERS
        )
        
        # Widgets du formulaire
        self.new_person_nom = ft.TextField(
            **input_style, label="Nom complet", expand=True,
            prefix_icon=ft.Icons.PERSON_OUTLINE_OUTLINED, capitalization=ft.TextCapitalization.CHARACTERS
        )
        self.new_person_tel = ft.TextField(
            **input_style, label="Téléphone", expand=True,
            prefix_icon=ft.Icons.PHONE_ANDROID_OUTLINED, input_filter=ft.NumbersOnlyInputFilter()
        )
        
        # widgets du formaulaire modifier personne
        self.edit_person_nom = ft.TextField(
            **input_style, expand=True, label="Nom", 
            prefix_icon=ft.Icons.PERSON_OUTLINE_OUTLINED
        )
        self.edit_person_tel = ft.TextField(
            **input_style, expand=True, label="Téléphone", 
            prefix_icon=ft.Icons.PHONE_ANDROID_OUTLINED, input_filter=ft.NumbersOnlyInputFilter()
        )
        self.selected_person_id = 0
        
        # Tableau des personnes
        self.table = ft.DataTable(
            **datatable_style,
            columns=[
                ft.DataColumn(
                    ft.Row(
                        controls=[
                            ft.Text("# N°")
                        ]
                    )
                ),
                ft.DataColumn(
                    ft.Row(
                        controls=[
                            ft.Image(src=resource_path("assets/icons/user-grey.svg"), width=18, height=18),
                            ft.Text("Nom")
                        ]
                    )
                ),
                ft.DataColumn(
                    ft.Row(
                        controls=[
                            ft.Image(src=resource_path("assets/icons/phone.svg"), width=18, height=18),
                            ft.Text("Téléphone")
                        ]
                    )
                ),
                ft.DataColumn(
                    ft.Row(controls=[ft.Text("Actions")])
                ),
            ],
            
        )
        
        # Conteneur du tableau avec défilement
        self.table_container = ft.ListView(
            controls=[self.table],
            expand=True
        )
        
        # details des produits dus par personne
        self.selected_rows = False
        self.selected_recap = []
        
        self.no_datas_detail = ft.Text(
            "Pas de produits dus pour cette personne".upper(), size=14, font_family="PEB",
            color="red", visible=False
        )
        self.det_table = ft.DataTable(
            **datatable_style,  
            columns=[
                ft.DataColumn(
                    ft.Row(
                        controls=[
                            ft.Checkbox(
                                fill_color="#f0f0f06", check_color=MAIN_COLOR, width=24, height=24, 
                                on_change=self.select_all
                            ),
                            ft.Text("Selectionner tout", size=16, font_family="PPM", color=ft.Colors.BLACK54)
                        ]
                    )
                ),
                ft.DataColumn(ft.Text("Produit")),
                ft.DataColumn(ft.Text("Qt commandée")),
                ft.DataColumn(ft.Text("Qté livrée")),
                ft.DataColumn(ft.Text("Reste")),
            ],
        )
        
        self.no_datas_recap = ft.Text("Pas de données".upper(), size=14, font_family="PEB", visible=False, color='red')
        self.recap_table = ft.DataTable(
            **datatable_style,
            columns=[
                ft.DataColumn(ft.Text("Produit")),
                ft.DataColumn(ft.Text("Qté restante"))
            ]
        )
        
        self.no_datas_item = ft.Text("Pas de données".upper(), size=16, font_family="PPL", visible=False, color="red")
        self.selected_items_table = ft.DataTable(
            **datatable_style,
            columns=[
                ft.DataColumn(ft.Text("Produit")),
                ft.DataColumn(ft.Text("Qté sélectionnée"))
            ]
        )
        #
        self.table_recap_global = ft.DataTable(
            **datatable_style,
            columns=[
                ft.DataColumn(ft.Row([ft.Text("produit")])),
                ft.DataColumn(ft.Row([ft.Text("qté commandée")])),
                ft.DataColumn(ft.Row([ft.Text("qté livrée")])),
                ft.DataColumn(ft.Row([ft.Text("reste à livrer")])),
            ]
        )
        self.nb_personnes = ft.Text("0 personne", size=14, font_family='PPM')
        
        # Layout principal
        self.content = ft.Column(
            spacing=15,
            controls=[
                ft.Column(
                    controls=[
                        ft.Text("Gestion des personnes", size=24, font_family="PEB"),
                        ft.Text(
                            "Manager les personnes avec précison", size=14, color='grey', font_family='PPM'
                        )
                    ], spacing=0
                ),
                ft.Divider(height=10, thickness=1, color=ft.Colors.TRANSPARENT),
                ft.Container(
                    border_radius=10, padding=20, bgcolor=BG_COLOR,
                    content=ft.Row(
                        controls=[
                            self.search_field,
                            MyButton(
                                "Nouvelle personne", 
                                my_width=None, 
                                my_icon=ft.Icons.PERSON_ADD,
                                click=self.open_new_person_container, 
                            )
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                    ),
                ),
                ft.Divider(height=10, thickness=1, color=ft.Colors.TRANSPARENT),
                self.table_container,
                ft.Divider(height=10, thickness=1, color=ft.Colors.TRANSPARENT),
            ]
        )
        self.current_personne = {
            "nom": "", "id": 0
        }
        
        # Charger les données
        self.load_datas()
        self.load_lists()
    
    def load_lists(self):
        products = self.cp.page.db.get_products_list()
        for produit in products:
            self.selected_recap.append(
                {
                   "produit_id": produit['id'],
                   "produit_nom": produit['nom'],   
                   "qte_restante": 0
                }
            )
        
        for item in self.selected_recap:
            print(item)
    
    def load_datas(self):
        """Charge les données dans le tableau"""
        try:
            personnes = self.cp.page.db.get_personnes()  
            self.table.rows.clear()
            
            if not personnes:
                # Afficher un message "Aucune donnée"
                self.table.rows.append(
                    ft.DataRow(cells=[
                        ft.DataCell(ft.Text("Aucun acheteur enregistré", text_align=ft.TextAlign.CENTER)),
                        ft.DataCell(ft.Text("-")),
                        ft.DataCell(ft.Text("-")),
                    ])
                )
            else:
                for p, personne in enumerate(personnes):
                    self.table.rows.append(
                        ft.DataRow(
                            cells=[
                                ft.DataCell(ft.Text(f"{p+1}")),
                                ft.DataCell(ft.Text(personne['nom'])),
                                ft.DataCell(ft.Text(personne['tel'])),
                                ft.DataCell(
                                    ft.Row(
                                        controls=[
                                            ActionButton(
                                               resource_path("assets/icons/list-collapse.svg"), 
                                               personne, self.open_details_personne_container
                                            ),
                                            ActionButton(
                                                resource_path("assets/icons/pencil-line.svg"), 
                                                personne, self.open_edit_person_window
                                            )
                                        ]
                                    )
                                )
                            ],
                        )
                    )
            
            # Mettre à jour le compteur
            
            self.cp.page.update()
            
        except Exception as e:
            print(f"Erreur chargement personnes: {e}")
            self.cp.show_alert(f"Erreur: {str(e)}", ft.Icons.ERROR, ft.Colors.RED)
    
    def open_edit_person_window(self, e):
        """Ouvre la fenêtre d'ajout"""
        self.edit_person_tel.value = e.control.data['tel']
        self.edit_person_nom.value = e.control.data['nom']
        self.selected_person_id = e.control.data['id']
         
        # Construire le contenu du formulaire
        self.cp.form_edit_person.controls.clear()
        self.cp.form_edit_person.controls = [
            ft.Container(
                padding=20,
                border=ft.border.only(bottom=ft.BorderSide(1, "#e0e0e0")),
                content=ft.Row(
                    controls=[
                        ft.Row(
                            controls=[
                                # ft.Icon(ft.Icons.PERSON_ADD, size=28, color="whi"),
                                ft.Text("Modifer personne", size=22, font_family="PEB"),
                            ],
                            spacing=10
                        ),
                        ft.Container(
                            content=ft.Image(src=resource_path("assets/icons/x.svg"), width=20, height=20),
                            on_click=self.close_edit_person_window, bgcolor="#f0f0f6"
                        )
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                ),
            ),
            ft.Container(
                padding=20,
                expand=True,
                content=ft.Column(
                    controls=[
                        ft.Text("Modifier les informations de la personne", size=14, font_family='PPM', color='grey'),
                        self.edit_person_nom,self.edit_person_tel,
                        MyButton(
                            "Enregistrer", 
                            click=self.save_edit_person, 
                            my_width=None, 
                            my_icon=ft.Icons.SAVE
                        ),
                    ],
                    spacing=15
                )   
            )
        ]
        
        self.cp.show_container(self.cp.edit_person_container)
        self.cp.page.update()
    
    def save_edit_person(self, e):
    #     """Enregistre les modifications d'une personne"""
        nom = self.edit_person_nom.value
        tel = self.edit_person_tel.value
        
        try:
            self.cp.page.db.update_personne(self.selected_person_id, nom, tel)
            self.load_datas()
            self.cp.show_alert("Personne Modifiée avec succès", ft.Icons.CHECK_CIRCLE, ft.Colors.GREEN)
                        
            self.edit_person_nom.value = None
            self.edit_person_tel.value = None
            self.selected_person_id = 0
            
        except Exception as ex:
            self.cp.show_alert(f"Erreur : {str(ex)}", ft.Icons.ERROR, ft.Colors.RED)
        
        self.cp.page.update()
      
    def close_edit_person_window(self, e):
        """Ferme la fenêtre"""
        self.edit_person_nom.value = None
        self.edit_person_tel.value = None
        
        self.cp.hide_container(self.cp.edit_person_container)
        self.cp.page.update()
    
    def open_new_person_container(self, e):
        # Construire le contenu du formulaire
        self.cp.form_edit_person.controls.clear()
        self.cp.form_edit_person.controls = [
            ft.Container(
                padding=20,
                border=ft.border.only(bottom=ft.BorderSide(1, "#e0e0e0")),
                content=ft.Row(
                    controls=[
                        ft.Row(
                            controls=[
                                # ft.Icon(ft.Icons.PERSON_ADD, size=28, color="whi"),
                                ft.Text("Nouvelle personne", size=22, font_family="PEB"),
                            ],
                            spacing=10
                        ),
                        ft.Container(
                            content=ft.Image(src=resource_path("assets/icons/x.svg"), width=20, height=20),
                            on_click=self.close_edit_person_window, bgcolor="#f0f0f6"
                        )
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                ),
            ),
            ft.Container(
                padding=20,
                expand=True,
                content=ft.Column(
                    controls=[
                        ft.Text(
                            "Entrez les informations de la personne", 
                            size=14, font_family='PPM', color='grey'
                        ),
                        self.new_person_nom,self.new_person_tel,
                        MyButton(
                            "Enregistrer", 
                            click=self.add_person, 
                            my_width=None, 
                            my_icon=ft.Icons.SAVE
                        ),
                    ],
                    spacing=15
                )   
            )
        ]
        
        self.cp.show_container(self.cp.edit_person_container)
        self.cp.page.update()
    
    def add_person(self, e):
        if self.new_person_nom.value and self.new_person_tel.value:
            self.cp.page.db.create_personne(
                self.new_person_nom.value, self.new_person_tel.value
                )
            
            self.new_person_nom.value = None
            self.new_person_tel.value = None
            
            self.cp.hide_container(self.cp.edit_person_container)
            self.cp.show_alert(
                "Personne ajoutée avec succès", 
                ft.Icons.CHECK_CIRCLE_SHARP, ft.Colors.LIGHT_GREEN
            )
            self.load_datas()
            self.cp.page.update()
        
    def filtrer_personnes(self, e):
        
        try:
            personnes = self.cp.page.db.get_personnes() 
            research = self.search_field.value.lower() if self.search_field.value else ""
            filtered_datas = list(
                filter(
                    lambda p: research in p['nom'].lower() or research in p['tel'].lower(), 
                    personnes
                )
            ) 
            self.table.rows.clear()
            
            if not filtered_datas:
                # Afficher un message "Aucune donnée"
                self.table.rows.append(
                    ft.DataRow(cells=[
                        ft.DataCell(ft.Text("Aucun acheteur enregistré", text_align=ft.TextAlign.CENTER)),
                        ft.DataCell(ft.Text("-")),
                        ft.DataCell(ft.Text("-")),
                    ])
                )
            else:
                for p, personne in enumerate(filtered_datas):
                    self.table.rows.append(
                        ft.DataRow(
                            cells=[
                                ft.DataCell(ft.Text(f"{p + 1}")),
                                ft.DataCell(ft.Text(personne['nom'])),
                                ft.DataCell(ft.Text(personne['tel'])),
                                ft.DataCell(
                                    ft.Row(
                                        controls=[
                                            ActionButton(
                                                resource_path("assets/icons/list-collapse.svg"), personne, self.open_details_personne_container
                                            ),
                                            ActionButton(
                                                resource_path("assets/icons/pencil-line.svg"), personne, self.open_edit_person_window
                                            )
                                        ]
                                    )
                                )
                            ],
                        )
                    )
            
            # Mettre à jour le compteur
            # self.person_count.value = str(len(filtered_datas))
            self.cp.page.update()
            
        except Exception as e:
            print(f"Erreur chargement personnes: {e}")
            self.cp.show_alert(f"Erreur: {str(e)}", ft.Icons.ERROR, ft.Colors.RED)
        
    def open_details_personne_container(self, e):
        # remplissage des données
        # details produit par personne
        details_dues = self.cp.page.db.get_details_facture_complete(e.control.data['nom'])
        self.det_table.rows.clear()
        
        self.current_personne['nom'] = e.control.data['nom']
        self.current_personne['id'] = e.control.data['id']
        
        if details_dues:
            for row in details_dues:
                self.det_table.rows.append(
                    ft.DataRow(
                        cells=[
                            ft.DataCell(
                                ft.Checkbox(
                                    fill_color="#f0f0f06", check_color=MAIN_COLOR, width=24, height=24, 
                                    data=row, on_change=self.selectionner_ligne
                                )
                            ),
                            ft.DataCell(ft.Text(row['produit_nom'])),
                            ft.DataCell(ft.Text(str(row['qte_commandee']))),
                            ft.DataCell(ft.Text(str(row['qte_livree']))),
                            ft.DataCell(ft.Text(str(row['qte_restante']))),
                        ],
                        data=row
                    )
                )
        
        else:
            self.no_datas_detail.visible = True
            self.no_datas_item.visible = True
            self.no_datas_recap.visible = True
        
        # recap produits par personne
        self.recap_table.rows.clear()
        recap = self.cp.page.db.get_grouped_by_produit_personne(e.control.data['nom'])
        
        if details_dues:
            for r, row in enumerate(recap):          
                self.recap_table.rows.append(
                    ft.DataRow(
                        cells=[
                            ft.DataCell(ft.Text(row['produit_nom'])),
                            ft.DataCell(ft.Text(row['total_restant'])),
                        ],
                    )
                )   
                
        # recap global par personne
        self.table_recap_global.rows.clear()
        
        for item in self.selected_recap:
            print("e control data", e.control.data['id'])
            recap_global = self.cp.page.db.get_total_by_personne_produit_filtered(
                e.control.data['id'], item['produit_id']
            ) 
            print("recap global", recap_global)
            if len(recap_global) > 0:
                self.table_recap_global.rows.append(
                    ft.DataRow(
                        cells=[
                            ft.DataCell(ft.Text(recap_global[0]['produit_nom'])),
                            ft.DataCell(ft.Text(recap_global[0]['total_commandee'])),
                            ft.DataCell(ft.Text(recap_global[0]['total_livree'])),
                            ft.DataCell(ft.Text(recap_global[0]['total_restant'])),
                        ]
                    )
                ) 
            
        
        # mise à jour de l'UI
        self.cp.form_details_personne.controls.clear()
        
        self.cp.form_details_personne.controls = [
            ft.Container(
                padding=20,
                border=ft.border.only(bottom=ft.BorderSide(1, "#e0e0e0")),
                content=ft.Row(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Text(f"Détails produits personne", size=24, font_family="PEB"),
                            ],
                            spacing=10
                        ),
                        ft.Container(
                            content=ft.Image(src=resource_path("assets/icons/x.svg"), width=20, height=20),
                            on_click=self.close_details_personne_container, bgcolor="#f0f0f6"
                        )
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                ),
            ),
            ft.Container(
                padding=ft.padding.only(left=20, right=20, bottom=20),
                expand=True,
                content=ft.Tabs(
                    tab_alignment=ft.TabAlignment.START, selected_index=0, expand=True,
                    animation_duration=300,
                    unselected_label_color='black54', label_color='black',
                    indicator_border_radius=30, indicator_border_side=ft.BorderSide(5, MAIN_COLOR),
                    indicator_tab_size=True,
                    tabs=[
                        ft.Tab(
                            tab_content = ft.Row(
                                expand=True,
                                controls=[
                                    ft.Image(src=resource_path("assets/icons/landmark.svg"), width=18, height=18),
                                    ft.Text("Details produits dûs", size=14, font_family="PPM")
                                ]
                            ),
                            content=ft.Container(
                                content=ft.Column(
                                    expand=True,
                                    controls=[
                                        ft.Divider(height=15, color=ft.Colors.TRANSPARENT),
                                        ft.Row(
                                            controls=[
                                                ft.Text("Détails produits dûs", size=16, font_family="PPM"),
                                                ft.Row(
                                                    controls=[
                                                        MyButton(
                                                            "Imprimer Rapport", ft.Icons.FILE_OPEN_OUTLINED, 
                                                            None, self.imprimer_rapport
                                                        )
                                                    ]
                                                )
                                            ],
                                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                                        ),
                                        ft.Divider(height=10, thickness=1, color=ft.Colors.TRANSPARENT),
                                        ft.Column(
                                            expand=True, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                            controls=[
                                                ft.ListView(
                                                    expand=True, controls=[self.det_table],
                                                ),
                                                self.no_datas_detail
                                            ],
                                        ),
                                        ft.Row(
                                            controls=[
                                                MyButton(
                                                    "Valider service", ft.Icons.COUNTERTOPS_OUTLINED, 
                                                    None, self.valider_sortie
                                                ),
                                            ], alignment=ft.MainAxisAlignment.END
                                        )
                                    ]
                                )
                            )
                        ),
                        ft.Tab(
                            tab_content = ft.Row(
                                expand=True,
                                controls=[
                                    ft.Image(src=resource_path("assets/icons/hand-coins.svg"), width=18, height=18),
                                    ft.Text("Recap produits dûs", size=14, font_family="PPM")
                                ]
                            ),
                            content=ft.Container(
                                content=ft.Column(
                                    expand=True,
                                    controls=[
                                        ft.Divider(height=15, color=ft.Colors.TRANSPARENT),
                                        ft.Row(
                                            expand=True,
                                            controls=[
                                                ft.Column(
                                                    expand=True,
                                                    controls=[
                                                        ft.Text("Récapitulatif", size=16, font_family="PEB"),
                                                        ft.Column(
                                                            expand=True, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                                            controls=[
                                                                ft.ListView(
                                                                    expand=True, controls=[self.recap_table],
                                                                ),
                                                                self.no_datas_recap
                                                            ]
                                                        )
                                                    ]
                                                ),
                                                ft.Column(
                                                    expand=True,
                                                    controls=[
                                                        ft.Text("Votre sélection", size=16, font_family="PEB"),
                                                        ft.Column(
                                                            expand=True, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                                            controls=[
                                                                ft.ListView(
                                                                    expand=True, controls=[self.selected_items_table],
                                                                ),
                                                                self.no_datas_item
                                                            ]
                                                        )
                                                    ]
                                                ),
                                            ]
                                        )
                                    ]
                                )
                            )
                        ), 
                        ft.Tab(
                            tab_content = ft.Row(
                                expand=True,
                                controls=[
                                    ft.Image(src=resource_path("assets/icons/hand-coins.svg"), width=18, height=18),
                                    ft.Text("Recap global", size=14, font_family="PPM")
                                ]
                            ),
                            content=ft.Container(
                                content=ft.Column(
                                    controls=[
                                        ft.Divider(height=15, color=ft.Colors.TRANSPARENT),
                                        ft.Row(
                                        controls=[
                                            ft.Text("Récap Global", size=22, font_family="PEB"),
                                            MyButton(
                                                "Exporter PDF", 
                                                ft.Icons.PICTURE_AS_PDF, 
                                                None, 
                                                self.exporter_recap_global_pdf
                                            )
                                        ],
                                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                                    ),
                                        ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
                                        ft.ListView(
                                            expand=True, controls=[self.table_recap_global]
                                        )
                                    ]
                                )
                            )
                        )
                    ]
                )
            )
        ]

        self.cp.show_container(self.cp.details_personne_container)
        self.cp.page.update()   
    
    def close_details_personne_container(self, e):
        for item in self.selected_recap:      
            item['qte_restante'] = 0
            
        self.selected_items_table.rows.clear()
        self.cp.hide_container(self.cp.details_personne_container)
        self.no_datas_detail.visible = False
        self.no_datas_item.visible = False
        self.no_datas_recap.visible = False
        self.cp.page.update()   
    
    def select_all(self, e):
            
        if self.selected_rows:
            for datarow in self.det_table.rows:
                datarow.cells[0].content.value = False
                
                for item in self.selected_recap:
                    if item['produit_id'] == datarow.data['produit_id']:
                        item['qte_restante'] -= datarow.data['qte_restante']

            self.selected_rows = False
        
        else:
            # comme on sélectionne toutes les lignes on  met d'abord les qté de la liste à 0
            for item in self.selected_recap:
                item['qte_restante'] = 0
                
            for datarow in self.det_table.rows:
                datarow.cells[0].content.value = True
                
                for item in self.selected_recap:
                    if item['produit_id'] == datarow.data['produit_id']:
                        item['qte_restante'] += datarow.data['qte_restante']
                
            self.selected_rows = True
        
        print("-----------------DEBUG RECAP SELECTIONS-----------------")
        print("produits sélectionnés")
        for item in self.selected_recap:
            print(item)
        
        self.selected_items_table.rows.clear()
        
        for item in self.selected_recap:
            if item['qte_restante'] != 0:
                self.selected_items_table.rows.append(
                    ft.DataRow(
                        cells=[
                            ft.DataCell(ft.Text(item['produit_nom'])),
                            ft.DataCell(ft.Text(item['qte_restante']))
                        ]
                    )
                )
        
        self.cp.page.update()
    
    def selectionner_ligne(self, e):
        if e.control.value:
            for item in self.selected_recap:
                if item['produit_id'] == e.control.data['produit_id']:
                    item['qte_restante'] += e.control.data['qte_restante']
        
        else:
            for item in self.selected_recap:
                if item['produit_id'] == e.control.data['produit_id']:
                    item['qte_restante'] -= e.control.data['qte_restante']
                    
        print("-----------------DEBUG RECAP SELECTIONS-----------------")
        print("produits sélectionnés")
        for item in self.selected_recap:
            print(item)
        
        self.selected_items_table.rows.clear()
        
        for item in self.selected_recap:
            if item['qte_restante'] != 0:
                self.selected_items_table.rows.append(
                    ft.DataRow(
                        cells=[
                            ft.DataCell(ft.Text(item['produit_nom'])),
                            ft.DataCell(ft.Text(item['qte_restante']))
                        ]
                    )
                )
        
        self.cp.page.update()

    def valider_sortie(self, e):
        # Récupérer les produits sélectionnés (ceux avec qte_restante > 0)
        produits_selectionnes = [item for item in self.selected_recap if item['qte_restante'] > 0]

        if not produits_selectionnes:
            self.cp.show_alert("Aucun produit sélectionné", ft.Icons.WARNING, ft.Colors.ORANGE)
            return

        # Étape 1 : Vérifier les stocks
        stocks_insuffisants = []
        for item in produits_selectionnes:
            prod_id = item['produit_id']
            qte_necessaire = item['qte_restante']
            stock_actuel = self.cp.page.db.find_stock_by_id(prod_id)
            if stock_actuel < qte_necessaire:
                stocks_insuffisants.append((item['produit_nom'], stock_actuel, qte_necessaire))

        if stocks_insuffisants:
            msg = "Stock insuffisant pour les produits suivants :\n"
            for nom, stock, besoin in stocks_insuffisants:
                msg += f"• {nom} : stock = {stock}, besoin = {besoin}\n"
            self.cp.show_alert(msg, ft.Icons.ERROR, ft.Colors.RED)
            return  # On arrête tout

        # Étape 2 : Tout est OK, on met à jour
        # 2a. Mettre à jour les lignes de détail sélectionnées
        for datarow in self.det_table.rows:
            if datarow.cells[0].content.value:  # case cochée
                ligne = datarow.data
                self.cp.page.db.update_qte_liv(ligne['qte_commandee'], ligne['id'])

        # 2b. Mettre à jour les stocks
        for item in produits_selectionnes:
            prod_id = item['produit_id']
            qte_livree = item['qte_restante']
            stock_actuel = self.cp.page.db.find_stock_by_id(prod_id)
            nouveau_stock = stock_actuel - qte_livree
            self.cp.page.db.update_stock_by_id(nouveau_stock, prod_id)

        # 2c. Réinitialiser l'interface
        # - Vider le tableau des sélections
        self.selected_items_table.rows.clear()
        # - Remettre à zéro les qte_restante dans selected_recap
        for item in self.selected_recap:
            item['qte_restante'] = 0

        # - Décocher toutes les lignes du tableau détails
        for datarow in self.det_table.rows:
            datarow.cells[0].content.value = False
        # - Cacher le conteneur et afficher un succès
        self.cp.hide_container(self.cp.details_personne_container)
        self.cp.show_alert("Sortie validée avec succès", ft.Icons.CHECK_CIRCLE, ft.Colors.LIGHT_GREEN)

        self.cp.page.update()

    # Dans votre fonction imprimer_rapport
    def imprimer_rapport(self, e):
        """Génère le rapport PDF avec choix de l'emplacement (version Flet)"""
        try:
            if not hasattr(self, 'current_personne') or not self.current_personne:
                self.cp.show_alert("Erreur: Aucune personne sélectionnée", ft.Icons.ERROR, ft.Colors.RED)
                return
            
            # Créer un FilePicker
            file_picker = ft.FilePicker(on_result=self.on_file_picker_result)
            self.cp.page.overlay.append(file_picker)
            self.cp.page.update()
            
            # Ouvrir le dialogue de sauvegarde
            file_picker.save_file(
                dialog_title="Enregistrer le rapport",
                file_name=f"Rapport_{self.current_personne['nom'].replace(' ', '_')}.pdf",
                allowed_extensions=["pdf"],
                initial_directory=None
            )
            
        except Exception as ex:
            print(f"Erreur: {ex}")
            self.cp.show_alert(f"Erreur: {str(ex)}", ft.Icons.ERROR, ft.Colors.RED)

    def on_file_picker_result(self, e: ft.FilePickerResultEvent):
        """Callback après le choix du fichier"""
        if e.path:
            # Sauvegarder le répertoire pour la prochaine fois
            import os
            
            # Générer le rapport
            from report_generator import generate_person_report
            output_path = generate_person_report(
                self.cp.page.db, 
                self.current_personne['nom'], 
                self.current_personne['id'], 
                e.path
            )
            
            self.cp.show_alert(
                f"Rapport enregistré: {output_path}", 
                ft.Icons.PICTURE_AS_PDF, 
                ft.Colors.GREEN
            )
            
    def exporter_recap_global_pdf(self, e):
        """Exporte le contenu de table_recap_global vers un PDF"""
        try:
            if not hasattr(self, 'current_personne') or not self.current_personne:
                self.cp.show_alert("Erreur: Aucune personne sélectionnée", ft.Icons.ERROR, ft.Colors.RED)
                return
            
            # Vérifier qu'il y a des données
            if not self.table_recap_global.rows:
                self.cp.show_alert("Aucune donnée à exporter", ft.Icons.WARNING, ft.Colors.ORANGE)
                return
            
            # Créer un FilePicker
            file_picker = ft.FilePicker(on_result=self.on_export_recap_pdf_result)
            self.cp.page.overlay.append(file_picker)
            self.cp.page.update()
            
            # Ouvrir le dialogue de sauvegarde
            file_picker.save_file(
                dialog_title="Enregistrer le récapitulatif global",
                file_name=f"Recap_Global_{self.current_personne['nom'].replace(' ', '_')}.pdf",
                allowed_extensions=["pdf"],
                initial_directory=None
            )
            
        except Exception as ex:
            print(f"Erreur: {ex}")
            self.cp.show_alert(f"Erreur: {str(ex)}", ft.Icons.ERROR, ft.Colors.RED)

    def on_export_recap_pdf_result(self, e: ft.FilePickerResultEvent):
        """Callback après le choix du fichier pour l'export du récapitulatif global"""
        if e.path:
            try:
                # Sauvegarder le répertoire pour la prochaine fois
                import os
                
                # Générer le PDF du récapitulatif global
                self.generer_pdf_recap_global(e.path)
                
            except Exception as ex:
                print(f"Erreur: {ex}")
                self.cp.show_alert(f"Erreur: {str(ex)}", ft.Icons.ERROR, ft.Colors.RED)

    def generer_pdf_recap_global(self, filepath):
        """Génère un PDF à partir des données de table_recap_global"""
        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.units import cm
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
            from datetime import datetime
            
            # Récupérer les données du tableau - Version corrigée
            data = []
            for row in self.table_recap_global.rows:
                # Accéder aux cellules correctement
                # row.cells est une liste d'objets DataCell
                produit = row.cells[0].content.value  # La première cellule contient le texte
                qte_cmd = row.cells[1].content.value
                qte_liv = row.cells[2].content.value
                qte_rest = row.cells[3].content.value
                
                # Convertir en nombres si nécessaire
                try:
                    qte_cmd_num = int(qte_cmd) if str(qte_cmd).isdigit() else 0
                    qte_liv_num = int(qte_liv) if str(qte_liv).isdigit() else 0
                    qte_rest_num = int(qte_rest) if str(qte_rest).isdigit() else 0
                except:
                    qte_cmd_num = 0
                    qte_liv_num = 0
                    qte_rest_num = 0
                
                data.append([produit, qte_cmd_num, qte_liv_num, qte_rest_num])
            
            if not data:
                self.cp.show_alert("Aucune donnée à exporter", ft.Icons.WARNING, ft.Colors.ORANGE)
                return
            
            # Créer le document
            doc = SimpleDocTemplate(
                filepath,
                pagesize=A4,
                topMargin=1.5*cm,
                bottomMargin=1.5*cm,
                leftMargin=1.5*cm,
                rightMargin=1.5*cm
            )
            
            # Styles
            styles = getSampleStyleSheet()
            
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=16,
                alignment=TA_CENTER,
                spaceAfter=20,
                fontName='Helvetica-Bold'
            )
            
            normal_style = ParagraphStyle(
                'CustomNormal',
                parent=styles['Normal'],
                fontSize=10,
                alignment=TA_LEFT,
                fontName='Helvetica'
            )
            
            total_style = ParagraphStyle(
                'TotalStyle',
                parent=styles['Normal'],
                fontSize=11,
                alignment=TA_RIGHT,
                fontName='Helvetica-Bold'
            )
            
            footer_style = ParagraphStyle(
                'FooterStyle',
                parent=styles['Normal'],
                fontSize=7,
                alignment=TA_CENTER,
                textColor=colors.grey
            )
            
            # Contenu du PDF
            story = []
            
            # Titre
            story.append(Paragraph("RÉCAPITULATIF GLOBAL", title_style))
            story.append(Spacer(1, 5))
            
            # Informations
            story.append(Paragraph(f"<b>Client :</b> {self.current_personne['nom']}", normal_style))
            story.append(Paragraph(f"<b>Date :</b> {datetime.now().strftime('%d/%m/%Y à %H:%M')}", normal_style))
            story.append(Spacer(1, 15))
            
            # Tableau
            table_data = [['Produit', 'Qté Commandée', 'Qté Livrée', 'Reste à livrer']]
            for row in data:
                table_data.append([row[0], str(row[1]), str(row[2]), str(row[3])])
            
            # Créer le tableau
            col_widths = [7*cm, 3.5*cm, 3.5*cm, 3.5*cm]
            table = Table(table_data, colWidths=col_widths)
            
            # Style du tableau
            table.setStyle(TableStyle([
                # En-tête
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2C3E50')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                ('TOPPADDING', (0, 0), (-1, 0), 8),
                
                # Grille
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                
                # Alignement
                ('ALIGN', (1, 1), (-1, -1), 'CENTER'),
                ('ALIGN', (0, 1), (0, -1), 'LEFT'),
                
                # Police pour le corps
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                
                # Alternance des couleurs
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F9F9F9')]),
                
                # Mettre en évidence la colonne des restes
                ('TEXTCOLOR', (3, 1), (3, -1), colors.HexColor('#E74C3C')),
                ('FONTNAME', (3, 1), (3, -1), 'Helvetica-Bold'),
            ]))
            
            story.append(table)
            
            # Total général
            total_restant = sum(row[3] for row in data)
            story.append(Spacer(1, 15))
            story.append(Paragraph(f"<b>Total général restant : {total_restant} article(s)</b>", total_style))
            
            # Pied de page
            story.append(Spacer(1, 20))
            story.append(Paragraph(f"Document généré le {datetime.now().strftime('%d/%m/%Y')} par GestionVentesMLM", footer_style))
            
            # Générer le PDF
            doc.build(story)
            
            self.cp.show_alert(
                f"Récapitulatif exporté avec succès!\n{filepath}", 
                ft.Icons.PICTURE_AS_PDF, 
                ft.Colors.GREEN
            )
            
            # Ouvrir le dossier contenant le fichier
            import os
            import subprocess
            dossier = os.path.dirname(filepath)
            if os.path.exists(dossier):
                subprocess.Popen(f'explorer "{dossier}"')
            
        except ImportError:
            self.cp.show_alert(
                "Module reportlab manquant. Installez-le avec: pip install reportlab", 
                ft.Icons.ERROR, 
                ft.Colors.RED
            )
        except Exception as ex:
            print(f"Erreur génération PDF: {ex}")
            import traceback
            traceback.print_exc()
            self.cp.show_alert(f"Erreur: {str(ex)}", ft.Icons.ERROR, ft.Colors.RED)
            """Version avec debug pour comprendre la structure"""
            try:
                # Debug: Afficher la structure de table_recap_global
                print("=== DEBUG table_recap_global ===")
                print(f"Nombre de lignes: {len(self.table_recap_global.rows)}")
                
                for i, row in enumerate(self.table_recap_global.rows):
                    print(f"\nLigne {i}:")
                    print(f"  Type de row: {type(row)}")
                    print(f"  Nombre de cellules: {len(row.cells)}")
                    for j, cell in enumerate(row.cells):
                        print(f"    Cellule {j}: {type(cell.content)}")
                        print(f"      content.value: {cell.content.value}")
                
                # Récupérer les données - Version robuste
                data = []
                for row in self.table_recap_global.rows:
                    # Extraire les valeurs de chaque cellule
                    valeurs = []
                    for cell in row.cells:
                        if hasattr(cell.content, 'value'):
                            valeurs.append(cell.content.value)
                        elif hasattr(cell.content, 'text'):
                            valeurs.append(cell.content.text)
                        else:
                            valeurs.append(str(cell.content))
                    
                    if len(valeurs) >= 4:
                        data.append(valeurs[:4])
                
                if not data:
                    self.cp.show_alert("Aucune donnée à exporter", ft.Icons.WARNING, ft.Colors.ORANGE)
                    return
                
                # Le reste du code de génération PDF identique...
                # (copier le code de génération PDF ci-dessus)
                
            except Exception as ex:
                print(f"Erreur: {ex}")
                import traceback
                traceback.print_exc()
                self.cp.show_alert(f"Erreur: {str(ex)}", ft.Icons.ERROR, ft.Colors.RED)
            
            
            
            
            
            
            
            