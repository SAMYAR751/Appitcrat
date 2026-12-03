import flet as ft


def main(page: ft.Page):
    page.title = 'My Awesome App'
    page.bgcolor = '#FFFFFF'
    page.padding = 24
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    controls = []
    controls.append(ft.Container(width=360, height=60, alignment=ft.Alignment.CENTER, content=ft.Text('Welcome to Appitcrat', size=26, color='#202020')))
    controls.append(ft.Container(width=340, height=54, content=ft.TextField(label='Enter your name', text_size=14)))
    controls.append(ft.Container(width=220, height=52, content=ft.Button(content=ft.Text('Get Started', color='#101510'), style=ft.ButtonStyle(bgcolor='#B7FF35'))))
    page.add(ft.Column(controls=controls, spacing=12, scroll=ft.ScrollMode.AUTO))


if __name__ == '__main__':
    ft.run(main)
