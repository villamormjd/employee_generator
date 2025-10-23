import sys
import random
import pandas as pd
from datetime import datetime, timedelta, date
from faker import Faker
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLineEdit, QPushButton,
    QLabel, QFileDialog, QMessageBox
)
from PySide6.QtCore import Qt
from src.config import config


class EmployeeGeneratorApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(config["window_title"])
        self.setGeometry(500, 300, 600, 500)
        self.folder_path = ""
        self.df = None
        self.fake = Faker()
        self.departments = config["departments"]
        self.data = []

        self.initialize_ui()

    def initialize_ui(self):
        layout = QVBoxLayout()

        self.label_title = QLabel(config["window_title"])
        self.label_title.setAlignment(Qt.AlignCenter)
        
        # Number of employees input
        self.num_input = QLineEdit()
        self.num_input.setPlaceholderText("Enter Employee Size")

        # Select folder button
        self.select_folder_btn = QPushButton("Select Folder")
        self.select_folder_btn.clicked.connect(self.select_folder)
        
        # Generate data button
        self.generate_btn = QPushButton("Start Generate Data")
        self.generate_btn.clicked.connect(self.generate_data)
        
        # Export button
        self.export_btn = QPushButton("Export")
        self.export_btn.clicked.connect(self.export_to_excel)
        
        # Message label
        self.message_label = QLabel("")
        self.message_label.setAlignment(Qt.AlignCenter)
        
        layout.addWidget(self.label_title)
        layout.addWidget(self.num_input)
        layout.addWidget(self.select_folder_btn)
        layout.addWidget(self.generate_btn)
        layout.addWidget(self.export_btn)
        layout.addWidget(self.message_label)

        self.setLayout(layout)


    def select_folder(self):
        """
            Define the folder selection path
        """
        folder = QFileDialog.getExistingDirectory(self, "Select Folder")
        if folder:
            self.folder_path = folder
            self.message_label.setText(f"Selected Folder:\n{folder}")


    def generate_data(self):
        """
            Generate Number of Dummy data based on input size
        """
        try:
            num_employees = int(self.num_input.text())
        except ValueError:
            QMessageBox.warning(self, "Input Error", "Enter Valid umber.")
            return

        if num_employees <= 0:
            QMessageBox.warning(self, "Input Error", "Employee size must greater than 0.")
            return
        
        self.generate_dummy_data(num_employees)

        self.df = pd.DataFrame(self.data)
        self.message_label.setText(f"Generated {num_employees} employee records")


    def generate_dummy_data(self, employee_size):
        """
            Use Faker to generate dummy data
        """
        for i in range(1, employee_size + 1):
            hire_date = self.fake.date_between(date(2020, 1, 1), date.today())
            self.data.append({
                "emp_id": i,
                "full_name": self.fake.name(),
                "department": random.choice(self.departments),
                "salary": random.randint(25000, 120000),
                "hire_date": hire_date
            })


    def export_to_excel(self):
        """
            Write dummy data to Excel
        """
        if self.df is None or self.df.empty:
            QMessageBox.warning(self, "No Data", "Please generate data first.")
            return

        if not self.folder_path:
            QMessageBox.warning(self, "No Folder", "Please select a folder to save the file.")
            return

        file_timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        file_path = f"{self.folder_path}/employees_{file_timestamp}.xlsx"

        # Create Summary Sheet
        summary = self.create_summary_sheet()

        # Write data to excel
        with pd.ExcelWriter(file_path, engine="openpyxl") as writer:
            self.df.to_excel(writer, sheet_name="Employees", index=False)
            summary.to_excel(writer, sheet_name="Summary", index=False)

        self.message_label.setText(f"File Generated Successfully\n{file_path}")
        QMessageBox.information(self, "Success", f"File saved as:\n{file_path}")


    def create_summary_sheet(self):
        """
            SUmamrize and Aggregate the salary by department.
        """
        summary = (self.df.groupby("department")["salary"]
                            .mean()
                            .reset_index()
                            .rename(columns={"salary": "average_salary"})
                    )
        
        summary["average_salary"] = summary["average_salary"].round(2)
        summary["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        return summary
    
