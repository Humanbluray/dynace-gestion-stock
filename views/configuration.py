import flet as ft
from utils import MAIN_COLOR, BG_COLOR
from components.components import MyButton
import time
from styles import login_style, CARD_BG


class Configuration(ft.View):
    def __init__(self, page: ft.Page):
        super().__init__(
            route="/config",
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            vertical_alignment=ft.MainAxisAlignment.CENTER,
            bgcolor=BG_COLOR
        )
        self.page = page

        self.name = ft.TextField(
            **login_style, label="Nom du bureau"
        )
        
        self.user = ft.TextField(
            **login_style,
            value="admin", disabled=True, prefix_icon=ft.Icons.PERSON_4_OUTLINED
        )
        self.password = ft.TextField(
            **login_style,
            label="Mot de passe *", prefix_icon=ft.Icons.LOCK_OUTLINE,
            password=True, can_reveal_password=True
        )
        self.confirm = ft.TextField(
            **login_style,
            label="Confirmer mot de passe *", prefix_icon=ft.Icons.LOCK_OUTLINE,
            password=True, on_blur=self.blur_confirm
        )
        self.confirm_icon = ft.Icon(
            ft.Icons.CHECK_CIRCLE, size=72, color=MAIN_COLOR,
            scale=ft.Scale(0), animate_scale=ft.Animation(300, ft.AnimationCurve.BOUNCE_OUT)
        )
        self.config_button = MyButton(
            "Valider", None, None, self.configurer_etablissement,
        )


        self.user_container = ft.Container(
            offset=ft.Offset(0, 0),
            animate_offset=ft.Animation(300, ft.AnimationCurve.EASE_IN),
            content=ft.Column(
                controls=[
                    ft.Divider(height=20, color=ft.Colors.TRANSPARENT),
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.PERSON_OUTLINE, size=24, color=ft.Colors.BLACK54),
                            ft.Text("Compte administrateur", size=20, font_family="PEB"),
                        ]
                    ),
                    ft.Divider(height=10, thickness=1),
                    self.user, self.password, self.confirm,
                ]
            )
        )
        self.etablissement_container = ft.Container(
            offset=ft.Offset(5, 0),
            animate_offset=ft.Animation(300, ft.AnimationCurve.EASE_IN),
            content=ft.Column(
                scroll=ft.ScrollMode.AUTO, expand=True,
                controls=[
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.STORE, size=24, color=ft.Colors.BLACK54),
                            ft.Text("Infos étbalissement", size=20, font_family="PEB"),
                        ]
                    ),
                    ft.Divider(height=10, thickness=1),
                    self.name,
                    ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
                    self.config_button
                ]
            )
        )
        self.step = ft.Text("étape 1".capitalize(), size=16, font_family="PPM", color="white")
        self.first_step = ft.Container(
            shape=ft.BoxShape.CIRCLE, bgcolor=MAIN_COLOR, alignment=ft.alignment.center,
            padding=20, disabled=True,
            content=ft.Text("1", size=14, font_family="PEB", color="white"),
            on_click=self.go_to_step, animate=300
        )
        self.second_step = ft.Container(
            shape=ft.BoxShape.CIRCLE, bgcolor="#f0f0f6", alignment=ft.alignment.center,
            padding=20, disabled=False,
            content=ft.Text("2", size=14, font_family="PEB", color="black"),
            on_click=self.go_to_step, animate=300
        )
        self.config_close = ft.SnackBar(
            content=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.CHECK_CIRCLE_OUTLINE, size=24, color=ft.Colors.LIGHT_GREEN),
                    ft.Text("Configuration terminée", size=16, font_family="PPM")
                ], alignment=ft.MainAxisAlignment.CENTER
            ),
            # show_close_icon=True, close_icon_color="white",
            behavior=ft.SnackBarBehavior.FLOATING,
            # clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
            duration=3000,
            margin=20, padding=10,
            width=400
        )
        self.controls=[
            ft.Container(
                margin=ft.margin.only(100, 50, 100, 50),
                padding=ft.padding.only(40, 20, 40, 20), 
                border_radius=16, expand=True, bgcolor="white",
                width=500,
                content=ft.Column(
                    controls=[
                        ft.Row(
                            alignment=ft.MainAxisAlignment.CENTER,
                            controls=[
                                ft.Icon(ft.Icons.STORE, size=36, color="black"),
                                ft.Row(
                                    controls=[
                                        ft.Text("Dyn", size=36, font_family="PEB"),
                                        ft.Text("Ace", size=36, font_family="PEB", color=MAIN_COLOR)      
                                    ], spacing=0
                                )
                            ], spacing=10
                        ),
                        ft.Divider(height=20, color=ft.Colors.TRANSPARENT),
                        ft.Row(
                            controls=[
                                ft.Text(
                                    "Configuration", size=24, font_family="PEB", 
                                    color=MAIN_COLOR, text_align=ft.TextAlign.CENTER
                                ),
                                ft.Container(
                                    border_radius=8, bgcolor="black", padding=5,
                                    alignment=ft.alignment.center, content=self.step
                                )
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                        ),
                        ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
                        ft.Row(
                            alignment=ft.MainAxisAlignment.CENTER,
                            spacing=5, controls=[
                                self.first_step, self.second_step
                            ]
                        ),
                        ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
                        ft.Stack(
                            controls=[
                                self.user_container,
                                ft.VerticalDivider(width=1, thickness=1),
                                self.etablissement_container
                            ],
                            alignment=ft.alignment.center
                        ),      
                    ]
                )
            )
        ]
    
    def blur_confirm(self, e):
        if self.confirm.value:
            if self.confirm.value == self.password.value:
                self.confirm.suffix_icon = ft.Icons.CHECK_CIRCLE_OUTLINE_OUTLINED
            
                self.confirm.update()
            else:
                self.confirm.suffix_icon = ft.Icons.CLOSE
                self.confirm.update()
    
    def go_to_step(self, e):
        if e.control.content.value == "1":
            self.first_step.bgcolor = MAIN_COLOR
            self.first_step.disabled = True
            self.first_step.content.color = "white"

            self.second_step.bgcolor = "#f0f0f6"
            self.second_step.disabled = False
            self.second_step.content.color = "black"
            
            self.user_container.offset = ft.Offset(0, 0)
            self.etablissement_container.offset = ft.Offset(5, 0)
            self.step.value = "étape 1".capitalize()
            self.page.update()
        
        else:
            self.second_step.bgcolor = MAIN_COLOR
            self.second_step.disabled = True
            self.second_step.content.color = "white"

            self.first_step.bgcolor = "#f0f0f6"
            self.first_step.disabled = False
            self.first_step.content.color = "black"

            self.user_container.offset = ft.Offset(-5, 0)
            self.etablissement_container.offset = ft.Offset(0, 0)
            self.step.value = "étape 2".capitalize()
            self.page.update()
            
            
    def configurer_etablissement(self, e):
        # gestion des erreurs...
        errors = 0
        for widget in (self.password, self.confirm):
            if widget.value is None:
                errors += 1
        
        if errors > 0:
            self.page.open(self.empty_fields)

        else:
            if self.password.value != self.confirm.value:
                self.page.open(self.password_error)
            
            else:
                # Add admin user
                datas: dict = dict(
                    current_user="admin", name="admin",
                    login ="admin", password=self.password.value, role="admin"
                )
                # Ajouter user
                self.page.db.create_user("admin", self.password.value, "admin")

                # Ajouter bureau
                self.page.db.create_office(self.name.value)
                

                self.page.open(self.config_close)
                time.sleep(4)
                # fin de l'avertissement...
                self.page.go('/')
            
            








