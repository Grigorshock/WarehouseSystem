from PyQt6.QtWidgets import (QMainWindow, QTableView, QDialog, QHBoxLayout, QLineEdit,
                             QPushButton, QComboBox, QSpinBox, QDoubleSpinBox,
                             QMessageBox, QHeaderView, QFormLayout, QWidget)
from PyQt6.QtCore import Qt, QAbstractTableModel
from PyQt6 import uic

from db import Database


class ProductModel(QAbstractTableModel):
    def __init__(self, data=None):
        super().__init__()
        self.products = data or []
        self.headers = ['ID', 'Название', 'Категория', 'Количество', 'Цена', 'Дата добавления']

    def rowCount(self, parent=None):
        return len(self.products)

    def columnCount(self, parent=None):
        return len(self.headers)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole:
            product = self.products[index.row()]
            return str(product[index.column()])
        return None

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole and orientation == Qt.Orientation.Horizontal:
            return self.headers[section]
        return None

    def get_product(self, row):
        if 0 <= row < len(self.products):
            return self.products[row]
        return None

    def update_product(self, row, product):
        if 0 <= row < len(self.products):
            self.products[row] = product
            self.dataChanged.emit(self.index(row, 0), self.index(row, self.columnCount() - 1))

    def delete_product(self, row):
        if 0 <= row < len(self.products):
            self.beginRemoveRows(self.index(0, 0), row, row)
            del self.products[row]
            self.endRemoveRows()

    def add_product(self, product):
        self.beginInsertRows(self.index(0, 0), len(self.products), len(self.products))
        self.products.insert(0, product)
        self.endInsertRows()


class ProductDialog(QDialog):
    def __init__(self, parent=None, product=None):
        super().__init__(parent)
        self.product = product
        self.setup_ui()

    def setup_ui(self):
        self.setWindowTitle("Добавить товар" if not self.product else "Редактировать товар")
        self.setModal(True)
        self.resize(400, 300)

        layout = QFormLayout()

        self.name_edit = QLineEdit()
        self.category_combo = QComboBox()
        self.category_combo.addItems(["Все категории", "Электроника", "Одежда", "Книги", "Продукты", "Другое"])
        self.quantity_spin = QSpinBox()
        self.quantity_spin.setRange(0, 10000000)
        self.price_spin = QDoubleSpinBox()
        self.price_spin.setRange(0, 99999999)
        self.price_spin.setDecimals(2)

        if self.product:
            self.name_edit.setText(self.product[1])
            self.category_combo.setCurrentText(self.product[2])
            self.quantity_spin.setValue(self.product[3])
            self.price_spin.setValue(self.product[4])

        layout.addRow("Название:", self.name_edit)
        layout.addRow("Категория:", self.category_combo)
        layout.addRow("Количество:", self.quantity_spin)
        layout.addRow("Цена:", self.price_spin)

        button_layout = QHBoxLayout()
        self.save_btn = QPushButton("Сохранить")
        self.cancel_btn = QPushButton("Отмена")

        self.save_btn.clicked.connect(self.accept)
        self.cancel_btn.clicked.connect(self.reject)

        button_layout.addWidget(self.save_btn)
        button_layout.addWidget(self.cancel_btn)

        layout.addRow(button_layout)
        self.setLayout(layout)

    def get_data(self):
        return (
            self.name_edit.text(),
            self.category_combo.currentText(),
            self.quantity_spin.value(),
            self.price_spin.value()
        )


class Warehouse_management_system(QWidget):
    def __init__(self):
        super().__init__()
        uic.loadUi("Warehouse_management_system.ui", self)
        self.db = Database()
        self.setup_ui()
        self.load_products()

    def setup_ui(self):
        self.search_edit.textChanged.connect(self.search_products)

        self.category_filter.addItems(["Все категории", "Электроника", "Одежда", "Книги", "Продукты", "Другое"])
        self.category_filter.currentTextChanged.connect(self.filter_products)

        self.model = ProductModel()
        self.tableView.setModel(self.model)
        self.tableView.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        self.tableView.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        self.add_btn.clicked.connect(self.add_product)
        self.edit_btn.clicked.connect(self.edit_product)
        self.delete_btn.clicked.connect(self.delete_product)

    def load_products(self, products=None):
        if products is None:
            products = self.db.get_all_products()
        self.model.products = products
        self.model.layoutChanged.emit()
        self.update_stats()

    def search_products(self):
        query = self.search_edit.text()
        if query:
            products = self.db.search_products(query)
            self.load_products(products)
        else:
            self.load_products()

    def filter_products(self):
        category = self.category_filter.currentText()
        if category == "Все категории":
            self.load_products()
        else:
            products = [p for p in self.db.get_all_products() if p[2] == category]
            self.load_products(products)

    def add_product(self):
        dialog = ProductDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            name, category, quantity, price = dialog.get_data()
            if name:
                product_id = self.db.add_product(name, category, quantity, price)
                products = self.db.get_all_products()
                new_product = next((p for p in products if p[0] == product_id), None)
                if new_product:
                    self.model.add_product(new_product)
                    self.update_stats()
                    self.load_products()
                    QMessageBox.information(self, "Успех", "Товар успешно добавлен!")
            else:
                QMessageBox.warning(self, "Ошибка", "Название товара не может быть пустым!")

    def edit_product(self):
        selected = self.tableView.selectionModel().selectedRows()
        if not selected:
            QMessageBox.warning(self, "Ошибка", "Выберите товар для редактирования!")
            return

        row = selected[0].row()
        product = self.model.get_product(row)
        if product:
            dialog = ProductDialog(self, product)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                name, category, quantity, price = dialog.get_data()
                if name:
                    self.db.update_product(product[0], name, category, quantity, price)
                    updated_product = (product[0], name, category, quantity, price, product[5])
                    self.model.update_product(row, updated_product)
                    self.update_stats()
                    QMessageBox.information(self, "Успех", "Товар успешно обновлен!")
                else:
                    QMessageBox.warning(self, "Ошибка", "Название товара не может быть пустым!")

    def delete_product(self):
        selected = self.tableView.selectionModel().selectedRows()
        if not selected:
            QMessageBox.warning(self, "Ошибка", "Выберите товар для удаления!")
            return

        row = selected[0].row()
        product = self.model.get_product(row)
        if product:
            reply = QMessageBox.question(
                self, "Подтверждение",
                f"Вы уверены, что хотите удалить товар '{product[1]}'?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                self.db.delete_product(product[0])
                self.model.delete_product(row)
                self.update_stats()
                self.load_products()
                QMessageBox.information(self, "Успех", "Товар успешно удален!")

    def update_stats(self):
        products = self.model.products
        total_products = len(products)
        total_quantity = sum(p[3] for p in products)
        total_value = sum(p[3] * p[4] for p in products)

        self.total_products_label.setText(f"Всего товаров: {total_products}")
        self.total_quantity_label.setText(f"Общее количество: {total_quantity}")
        self.total_value_label.setText(f"Общая стоимость: {total_value:.2f} руб.")
