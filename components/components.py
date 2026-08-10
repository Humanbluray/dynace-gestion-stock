import flet as ft
from utils import (
    MAIN_COLOR, format_milliers_fr, separateur_milliers,
    SECOND_COLOR,
)
from typing import List


class MyButton(ft.ElevatedButton):
    def __init__(self, title: str, my_icon, my_width, click):
        super().__init__(
            scale=ft.Scale(1), animate_scale=ft.Animation(300, ft.AnimationCurve.EASE_OUT_CUBIC),
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=ft.border_radius.all(12)),
                bgcolor=MAIN_COLOR, color=ft.Colors.WHITE,
                padding=ft.padding.symmetric(horizontal=30, vertical=15), 
            ),
            on_click=click, 
            width=my_width, 
            height=42, 
            # on_hover=self.hover_effect,
            elevation=0,
        )
        self.title = ft.Text(
            title.capitalize(), size=16, font_family="PPM",
        )
        self.my_icon = ft.Icon(
            my_icon, size=20, color="white", visible=False if my_icon is None else True,  
        )
        self.content=ft.Row(
            controls=[
                self.my_icon,
                self.title
            ], alignment=ft.MainAxisAlignment.CENTER
        )

    def hover_effect(self, e):
        if e.data == 'true':
            self.scale = 1.05
            self.bgcolor = SECOND_COLOR
            self.update()
        else:
            self.scale = 1
            self.bgcolor = MAIN_COLOR
            self.update()


class StyledButton(ft.Container):
    def __init__(self, title: str, my_icon: str, click):
        super().__init__(
            padding=ft.padding.only(10, 8, 10, 8),
            border_radius=10, bgcolor="#f0f0f6",
            on_click=click, on_hover=self.hover_effect,
            content=ft.Row(
                controls=[
                    ft.Icon(my_icon, size=16, color=ft.Colors.BLACK87),
                    ft.Text(title.capitalize(), size=16, font_family="PPB", color=ft.Colors.BLACK87)
                ], alignment=ft.MainAxisAlignment.CENTER
            )
        )
    
    def hover_effect(self, e):
        if e.data == "true":
            for item in self.content.controls:
                item.color = MAIN_COLOR
                item.update()
        else:
            for item in self.content.controls:
                item.color = ft.Colors.BLACK87
                item.update()


class ColoredIcon(ft.Container):
    def __init__(self, my_icon: str,color: str, bg_color: str, data, click):
        super().__init__(
            bgcolor=bg_color, alignment=ft.alignment.center, padding=2,
            shape=ft.BoxShape.CIRCLE,
            content=ft.Icon(my_icon, size=16, color=color),
            data=data, on_click=click
        )


class ActionButton2(ft.Card):
    def __init__(self, icone: str, elevation:int, badge: object, click: any):
        super().__init__(
            elevation=elevation, shape=ft.RoundedRectangleBorder(radius=10)
        )
        self.icone = icone
        self.mon_icone = ft.Image(
            icone, width=18, height=18,
            scale=ft.Scale(1),
            animate_scale=ft.Animation(300, ft.AnimationCurve.EASE_IN)
        )
        self.content = ft.Container(
            border=ft.border.all(1, "#f0f0f6"), bgcolor="white",
            border_radius=10, padding=8, badge=badge, on_click=click,
            on_hover=self.hover_effect,
            content=ft.Row(
                controls=[
                    self.mon_icone
                ], alignment=ft.MainAxisAlignment.CENTER
            )

        )
    
    def hover_effect(self, e):
        if e.data == "true":
            self.mon_icone.scale = 1.02
        else:
            self.mon_icone.scale = 1
        
        self.update()


class BoutonDaction(ft.Container):
    def __init__(self, src:str, click: any):
        super().__init__(
            content=ft.Row(
                controls=[
                    ft.Image(src=src, width=20, height=20)
                ], alignment=ft.MainAxisAlignment.CENTER
            ),
            padding=5, on_click=click,
        )


class FactureContainer(ft.ListTile):
    def __init__(self, datas: dict):
        super().__init__(
            data=datas, 
            title=ft.Text(
                datas['numero'], size=17, font_family="PEB",
            ),
            subtitle=ft.Text(datas['nom'], size=15, font_family="PPM", color="grey"),
        )
        self.datas = datas
        
        if datas['statut'].lower() == "soldée":
            self.couleur_icone = ft.Colors.TEAL_300
            self.bg_couleur = ft.Colors.TEAL_50
            self.icone = ft.Icons.CHECK
        
        elif datas['statut'].lower() == "non soldée":
            self.couleur_icone = ft.Colors.PINK_300
            self.bg_couleur = ft.Colors.PINK_50
            self.icone = ft.Icons.CHECK
            

class PersonneContainer(ft.ListTile):
    def __init__(self, cp, datas: dict):
        super().__init__(
            data=datas
        )
        self.cp = cp
        self.datas = datas
        
        self.title = ft.Text(datas['nom'], size=24, font_family="PPM")  
        self.subtitle = ft.Text(datas['tel'], size=13, font_family='PPM', color="grey")  
        self.leading = ft.Icon(ft.Icons.PERSON_OUTLINE_OUTLINED, size=36, color="black")
        self.trailing = ft.PopupMenuButton(
            items=[
                ft.PopupMenuItem(
                    content=ft.Text("Récpitulatif", size=16)
                )
            ]
        )
        

class ActionButton(ft.Container):
    def __init__(self, icone: str, data: any, click: any):
        super().__init__(
            bgcolor=None, on_hover=self.hover_effect, padding=5,
            scale=ft.Scale(1),
            animate_scale=ft.Animation(300, ft.AnimationCurve.EASE_OUT),
            on_click=click,
            data=data
        )
        self.icone = icone
        self.mon_icone = ft.Image(
            icone, width=20, height=20,
        )
        self.content = ft.Row(
                controls=[
                    self.mon_icone
                ], alignment=ft.MainAxisAlignment.CENTER
            )
    
    def hover_effect(self, e):
        if e.data == "true":
            self.scale = 1.1
        else:
            self.scale = 1
        
        self.update()      