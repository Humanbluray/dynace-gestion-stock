import flet as ft
from utils import MAIN_COLOR, SECOND_COLOR, BG_COLOR
from components.components import MyButton
from styles import login_style


class Login(ft.View):
    def __init__(self, page: ft.Page):
        super().__init__(
            route="/",
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            vertical_alignment=ft.MainAxisAlignment.CENTER,
            bgcolor=BG_COLOR, padding=0
        )
        self.page = page
        self.login = ft.TextField(
            **login_style, label="Login",
            prefix_icon=ft.Icons.PERSON_OUTLINE_OUTLINED,
        )
        self.password = ft.TextField(
            **login_style, label="password",
            prefix_icon=ft.Icons.LOCK_OUTLINE,
            password=True, can_reveal_password=True
        )
        self.bt_connect = MyButton(
            "Se connecter", None, None, self.set_connection
        )
        self.bt_enter = MyButton(
            "Entrer", None, 120, self.entrer
        )
        self.login_ct = ft.Container(
            padding=40, expand=True,
            offset=ft.Offset(10, 0),
            animate_offset=ft.Animation(300, ft.AnimationCurve.EASE_IN),
            content=ft.Container(
                border_radius=16, bgcolor="white", padding=40, width=400, 
                content=ft.Column(
                    controls=[
                        ft.Row(
                            alignment=ft.MainAxisAlignment.CENTER,
                            controls=[
                                ft.Icon(ft.Icons.STORE_MALL_DIRECTORY, size=36, color="black"),
                                ft.Row(
                                    controls=[
                                        ft.Text("Dyn", size=36, font_family="PEB", color=MAIN_COLOR),
                                        ft.Text("Ace", size=36, font_family="PEB", color=SECOND_COLOR)
                                    ], spacing=0
                                )
                            ], spacing=10
                        ),
                        ft.Divider(height=20, color=ft.Colors.TRANSPARENT),
                        ft.Text("Connexion", font_family="PEB", size=28),
                        ft.Divider(height=20, color=ft.Colors.TRANSPARENT),
                        self.login,
                        self.password,
                        ft.Divider(height=1, color=ft.Colors.TRANSPARENT),
                        self.bt_connect,
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER
                )
            )
        )
        self.alert = ft.AlertDialog(
            title=ft.Text("Erreur connexion", size=18, font_family="PEB"),
            content=ft.Text("Identifiants incorrects", size=16, font_family="PPM")
        )
        self.page.overlay.append(self.alert)

        self.first_ct = ft.Container(
            padding=10, alignment=ft.alignment.center, 
            bgcolor=BG_COLOR, expand=True,
            offset=ft.Offset(0, 0),
            animate_offset=ft.Animation(300, ft.AnimationCurve.EASE_IN),
            content=ft.Column(
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.CENTER,
                        controls=[
                            ft.Icon(ft.Icons.STORE_MALL_DIRECTORY, size=50, color="black"),
                            ft.Row(
                                controls=[
                                    ft.Text("Dyn", size=50, font_family="PEB", color=MAIN_COLOR),
                                    ft.Text("Ace", size=50, font_family="PEB", color=SECOND_COLOR)
                                ], spacing=0
                            )
                        ], spacing=10
                    ),
                    ft.Text(
                        "Gérer votre stock",
                        size=18, font_family="PPM"
                    ),
                    ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
                    self.bt_enter
                ], spacing=0,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.CENTER,
            )
        )
        self.controls = [
            ft.Stack(
                expand=True,
                controls=[
                    self.first_ct, self.login_ct
                ], alignment=ft.alignment.center
            ),
        ]
    
    def set_connection(self, e):

        user_datas = {
            "login": self.login.value.strip(),
            "password": self.password.value.strip()
        }

        try:
            result = self.page.db.auth_user(user_datas=user_datas)

            if result:

                # try:
                #     self.page.client_storage.set(
                #         "current_user",
                #         user_datas["login"]
                #     )
                # except Exception as e:
                #     print("client_storage warning:", e)

                # try:
                #     self.page.client_storage.set(
                #         "role",
                #         self.page.db.get_user_role(user_datas=user_datas)
                #     )
                # except Exception as e:
                #     print("role storage warning:", e)

                self.page.go("/home")

            else:
                self.alert.open = True
                self.alert.update()

        except Exception as ex:
            import traceback
            print("LOGIN ERROR:", ex)
            traceback.print_exc()
    
    def entrer(self, e):
        # Si c'est la première connexion, aller à la page de configuration
        if self.page.db.check_first_connexion():
            self.page.go("/config")
        else:
            # Sinon, afficher le formulaire de connexion
            self.first_ct.offset = ft.Offset(-10, 0)
            self.login_ct.offset = ft.Offset(0, 0)
            self.first_ct.update()
            self.login_ct.update()






