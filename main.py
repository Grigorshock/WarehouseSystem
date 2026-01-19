import sys

from PyQt6.QtWidgets import QMainWindow, QApplication

from WarehouseSystem.registration import WelcomeWindow, LoginWindow, RegisterWindow

from PyQt6 import uic


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        uic.loadUi('main_window.ui', self)
        self.init_windows()

    def init_windows(self):
        self.welcome_window = WelcomeWindow(self.stackedWidget)
        self.login_window = LoginWindow(self.stackedWidget)
        self.register_window = RegisterWindow(self.stackedWidget)

        self.stackedWidget.addWidget(self.welcome_window)
        self.stackedWidget.addWidget(self.login_window)
        self.stackedWidget.addWidget(self.register_window)

        self.stackedWidget.setCurrentIndex(0)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())