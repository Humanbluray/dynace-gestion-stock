import flet as ft 


class Dashboard(ft.Container):
    def __init__(self, ):
        super().__init__(
            expand=True, padding=20
        )
        self.ocntentr = ft.Column(
            controls=[
                ft.Text("Dashboard")
            ]
        )