import flet as ft
from utils import MAIN_COLOR, SECOND_COLOR, BG_COLOR


class ItemMenu(ft.Container):
    def __init__(self, title: str, my_icon: str, my_icon_2: str, visible:bool):
        super().__init__(
            shape=ft.BoxShape.RECTANGLE,
            visible=visible,
            padding=ft.padding.only(
                left=20, right=5, top=10, bottom=10
            ),
            border_radius=10, width=190,
            expand=True, animate=100,
            scale=ft.Scale(1), 
            animate_scale=ft.Animation(300, ft.AnimationCurve.EASE_IN),
            on_hover=self.hover_ct
        )
        self.title = title
        self.my_icon = my_icon
        self.my_icon_2 = my_icon_2
        self.is_clicked = False

        self.visuel = ft.Icon(
            self.my_icon, size=20, 
            color=ft.Colors.BLACK87,
            visible=True
        )
        self.visuel_2 = ft.Icon(
            self.my_icon_2, size=20, 
            color="white",
            visible=False
        )

        self.name = ft.Text(
            title.capitalize(),
            font_family="PPM",
            size=18,
            color=ft.Colors.BLACK87
        )
        self.name_2 = ft.Text(
            title.capitalize(),
            font_family="PPB",
            size=18,
            color="white",
            visible=False
        )
        self.selected = ft.Row(
            controls=[self.visuel, self.name], 
            spacing=10, 
        )
        self.unselected = ft.Row(
            controls=[self.visuel_2, self.name_2], 
            spacing=10, 
        )
        self.content = ft.Stack(
            expand=True, alignment=ft.alignment.center,
            controls=[
                self.selected, self.unselected  
            ]
        )

    def hover_ct(self, e):
        if e.data == "true":
            self.scale = 1.05
            self.name.color = MAIN_COLOR
            self.visuel.color = MAIN_COLOR
            self.name_2.color = BG_COLOR
            self.visuel_2.color = BG_COLOR
            self.update()

        else:
            self.scale = 1
            self.name.color = ft.Colors.BLACK87
            self.visuel.color = ft.Colors.BLACK87
            self.name_2.color = "white"
            self.visuel_2.color = "white"
            self.update()

        e.control.update()

    def set_is_clicked_true(self):
        self.is_clicked = True
        self.visuel.visible = False
        self.name.visible = False
        self.name_2.visible = True
        self.visuel_2.visible = True
        self.bgcolor = SECOND_COLOR

    def set_is_clicked_false(self):
        self.is_clicked = False
        self.visuel.visible = True
        self.name.visible = True
        self.name_2.visible = False
        self.visuel_2.visible = False
        self.bgcolor = None
 
