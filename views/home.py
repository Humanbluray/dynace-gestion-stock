import flet as ft
from components.menu import NavBar
from components.components import ActionButton
from utils import (
    MAIN_COLOR,
    resource_path, BG_COLOR,
)
from styles import intern_ct_style, ct_style, radio_style, stat_style


class Home(ft.View):
    def __init__(self, page: ft.Page):
        super().__init__(
            route="/home",
            vertical_alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            padding=0,
            bgcolor=BG_COLOR
        )
        self.page = page
        self.left_container = ft.Container(
            **stat_style, margin=ft.margin.only(left=20, right=0, top=20, bottom=20),
            width=240,
            content=ft.Column(
                controls=[
                    ft.Column(
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.START,
                                controls=[
                                    ft.VerticalDivider(width=20, color=ft.Colors.TRANSPARENT),
                                    ft.Icon(ft.Icons.STORE_MALL_DIRECTORY, size=22, color="black"),
                                    ft.Row(
                                        controls=[
                                            ft.Text("Dyn", size=22, font_family="PEB"),
                                            ft.Text("Ace", size=22, font_family="PEB", color=MAIN_COLOR)
                                        ], spacing=0,
                                    )
                                ], spacing=10
                            ),
                            ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
                            NavBar(self),
                        ], horizontal_alignment=ft.CrossAxisAlignment.START
                    ),
                    ft.Column(
                        controls=[
                            ft.Text("By VAN TECH", size=13, font_family="PPM"),
                            ft.Text("+237 655 21 24 86", size=13, font_family="PPM")
                        ],
                        spacing=0
                    )
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN
            ),
        )
        self.my_content = ft.Column(
            expand=True,
            controls=[
                ft.Container(
                    expand=True, bgcolor="white", alignment=ft.alignment.center,
                    border_radius=10, content=ft.Column(
                        controls=[
                            ft.Text("Dynace STocks est un produit de VAN TECH", size=24, font_family="PEB"),
                            ft.Row(
                                controls=[
                                    ft.Icon(ft.Icons.PHONE_ANDROID, size=24, color=ft.Colors.BLACK54),
                                    ft.Text("+237 655 21 24 86", size=16, font_family="PPM"),
                                ], alignment=ft.MainAxisAlignment.CENTER
                            ),
                            ft.Row(
                                controls=[
                                    ft.Icon(ft.Icons.MAIL_OUTLINE_OUTLINED, size=24, color=ft.Colors.BLACK54),
                                    ft.Text("vantech.infos@gmail.com", size=16, font_family="PPM"),
                                ], alignment=ft.MainAxisAlignment.CENTER
                            )
                        ],
                        alignment=ft.MainAxisAlignment.CENTER,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER
                    )
                )
            ]
        )
        self.main_content = ft.Container(
            **stat_style, content=self.my_content, expand=True,
            margin=ft.margin.only(left=0, right=20, top=20, bottom=20)
        )
        self.main_window = ft.Row(
            expand=True,
            controls=[
                self.left_container,
                self.main_content
            ], spacing=15
        )
        
        # Section nouvelles factures
        self.form_new_bill = ft.Column(spacing=20, expand=True)
        self.new_bill_container = ft.Container(
            **ct_style,
            content=ft.Container(
                **intern_ct_style,
                width=950, height=600, padding=0,
                content=self.form_new_bill, 
            )
        )
        
        # Section choix du type de facture
        self.facture_type_form = ft.Column()
        self.type_facture_container = ft.Container(
            **ct_style,
            content=ft.Container(
                **intern_ct_style, width=300, height=300, padding=0,
                content=self.facture_type_form
            )
        )
        
        # Section nouvelles personnes (à ajouter)
        self.form_new_person = ft.Column(spacing=20, expand=True)
        self.new_person_container = ft.Container(
            **ct_style,
            content=ft.Container(
                **intern_ct_style,
                width=450, height=300, padding=0,
                content=self.form_new_person, 
            )
        )
        # Section modifier persones
        self.form_edit_person = ft.Column(spacing=20, expand=True)
        self.edit_person_container = ft.Container(
            **ct_style,
            content=ft.Container(
                **intern_ct_style,
                width=450, height=320, padding=0,
                content=self.form_edit_person, 
            )
        )
        
        # Section voir details par facture
        self.form_facture_details = ft.Column(spacing=20, expand=True)
        self.facture_details_container = ft.Container(
            **ct_style,
            content=ft.Container(
                **intern_ct_style,
                width=800, height=550, padding=0,
                content=self.form_facture_details, 
            )
        )
        
        # Section voir details factures pour un acheteur
        self.form_details_personne = ft.Column(spacing=20, expand=True)
        self.details_personne_container = ft.Container(
            **ct_style,
            content=ft.Container(
                **intern_ct_style,
                width=800, height=650, padding=0,
                content=self.form_details_personne, 
            )
        )
        
        # Section ajouter produit
        self.form_new_produit = ft.Column(spacing=20, expand=True)
        self.new_produit_container = ft.Container(
            **ct_style,
            content=ft.Container(
                **intern_ct_style,
                width=500, height=350, padding=0,
                content=self.form_new_produit, 
            )
        )
        
        # Section ajouter entree
        self.form_new_entry = ft.Column(spacing=20, expand=True)
        self.new_entry_container = ft.Container(
            **ct_style,
            content=ft.Container(
                **intern_ct_style,
                width=650, height=650, padding=0,
                content=self.form_new_entry 
            )
        )
        
        # Section modifier factures
        self.form_edit_facture = ft.Column(
            expand=True, spacing=20
        )
        self.edit_facture_container = ft.Container(
            **ct_style, content=ft.Container(
                **intern_ct_style, width=800, height=600, padding=0,
                content=self.form_edit_facture
            )
        )

        # Section solde partiel
        self.form_partial_facture = ft.Column(spacing=20, expand=True)
        self.partial_facture_container = ft.Container(
            **ct_style,
            content=ft.Container(
                **intern_ct_style, width=800, height=600,
                content=self.form_partial_facture
            )
        )
        
        # Main layout
        self.controls = [
            ft.Stack(
                expand=True,
                controls=[
                    self.main_window,
                    self.new_bill_container,
                    self.new_person_container,  
                    self.edit_person_container,
                    self.type_facture_container,
                    self.facture_details_container,
                    self.details_personne_container,
                    self.new_produit_container,
                    self.new_entry_container,
                    self.edit_facture_container,
                    self.partial_facture_container,
                ]
            )
        ]
    
        # overlays
        self.snack_message = ft.Text(size=15, font_family="PPM", color="white")
        self.snack_icon = ft.Icon(size=20)
        self.snack_alert = ft.SnackBar(
            content=ft.Row(
                controls=[
                    self.snack_icon, self.snack_message
                ], 
                alignment=ft.MainAxisAlignment.START
            ),
            show_close_icon=True, 
            close_icon_color="white",
            behavior=ft.SnackBarBehavior.FIXED,
            clip_behavior=ft.ClipBehavior.HARD_EDGE,
            duration=4000,
            margin=0,
            padding=10,
            elevation=0,
            bgcolor="black",
        )
    
    def show_container(self, container):
        # 1. Rendre le fond sombre visible
        container.visible = True
        container.update() # Update intermédiaire pour afficher le fond
        
        # 2. Animer l'apparition de la carte (Zoom in)
        container.content.scale = 1
        self.page.update()
    
    def hide_container(self, container):
        # 1. Reculer
        container.content.scale = 0
        
        # 2. Rendre invisible
        container.visible = False
        self.page.update()
    
    def show_alert(self, message: str, icon: str, icon_color: str):
        self.snack_icon.name = icon
        self.snack_icon.color = icon_color
        self.snack_message.value = message
        self.page.open(self.snack_alert)
        self.page.update()


        
        
        
        