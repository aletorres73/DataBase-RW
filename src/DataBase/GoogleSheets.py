import gspread
import pandas as pd

class GoogleSheet:
    def __init__(self,file_name, document, **kwargs):
        """
            file_name: Path to the JSON document for Google Sheets API authentication.
            document: Name of the Google Sheets document in Drive.
            **kwargs: If set to allSheets, gspread will download all worksheets. 
            Other options can be Clientes, Ordenes, Pedidos, Facturación, or Registro de pagos.

        """
        self.gc = gspread.service_account(filename=file_name)
        self.document = self.gc.open(document)
        self.worksheets = ['Clientes', 'Ordenes', 'Pedidos', 'Facturacion', 'Registro de pagos']
        
        if kwargs['sheet'] == 'allSheets':
            self.sheets = self.document.worksheets()
        else:
            for _,value in kwargs.items():
                self.sheet = self.document.worksheet(value)

    def read_data(self, sheet: gspread.worksheet, range):
        try:
            data = sheet.get(range)
            return data
        except gspread.exceptions.APIError as e:
            print(f"Error al leer datos: {e}")
            return None
        
    def getAllSheets(self):
        sheet_names = self.worksheets
        listSheets = [self.getDf(sheet_name) for sheet_name in sheet_names]
        return listSheets
        
    def getDf(self, sheet_name):
        if sheet_name == 'Ordenes':
            sheet = self.sheets[1]
            if sheet.title == sheet_name:
                values = self.read_data(sheet,"A:W")
                df = pd.DataFrame(values[1:], columns=values[0])
                df['Fecha de carga'] = df['Fecha de carga'].replace('', pd.NA)
                df = df.dropna(subset=['Fecha de carga'])
                return df
            else:
                self.printError(sheet.title, sheet_name)

        elif sheet_name == 'Pedidos':
            sheet = self.sheets[2]
            if sheet.title == sheet_name:
                values = self.read_data(sheet,"A:N")
                df = pd.DataFrame(values[1:], columns=values[0])
                return df
            else:
                self.printError(sheet.title, sheet_name)

        elif sheet_name == 'Clientes':
            sheet = self.sheets[0]
            if sheet.title == sheet_name:
                values = self.read_data(sheet,"A:L")  # Ajusta la columna según la hoja de trabajo
                df = pd.DataFrame(values[1:], columns=values[0])
                return df
            else:
                self.printError(sheet.title, sheet_name)

        elif sheet_name == 'Facturacion':
            sheet = self.sheets[3]
            if sheet.title == sheet_name:
                values = self.read_data(sheet,"A:M")  # Ajusta la columna según la hoja de trabajo
                df = pd.DataFrame(values[1:], columns=values[0])
                return df
            else:
                self.printError(sheet.title, sheet_name)


        elif sheet_name == 'Registro de pagos':
            sheet = self.sheets[4]
            if sheet.title == sheet_name:
                values = self.read_data(sheet,"A:L")  # Ajusta la columna según la hoja de trabajo
                df = pd.DataFrame(values[1:], columns=values[0])
                return df
            else:
                self.printError(sheet.title, sheet_name)

        else:
            print(f"GS: No hay información en la hoja de trabajo '{sheet_name}'\n")
            return pd.DataFrame()
    
    def printError(self, sheet_title: str, sheet: str):
        print (f"getDf error: title sheet is {sheet_title} but sheet name founded is {sheet}\n")

    # def read_data_by_uid(self, uid):
    #     data = self.sheet.get_all_records()
    #     df = pd.DataFrame(data)
    #     filtered_data = df[df['uid'] == uid]
    #     return filtered_data

    # def write_data(self, range, values): #range ej "A1:V1". values must be a list of list
    #     self.sheet.update(range, values)

    # def write_data_by_uid(self, uid, values): 
    #     # Find the row index based on the UID
    #     cell = self.sheet.find(uid)
    #     row_index = cell.row
    #     # Update the row with the specified values
    #     self.sheet.update(f"A{row_index}:E{row_index}", values)

    # def get_last_row_range(self):   
    #     last_row = len(self.sheet.get_all_values()) + 1
    #     data = self.sheet.get_values()
    #     range_start = f"A{last_row}"
    #     range_end = f"{chr(ord('A') + len(data[0]) - 1)}{last_row}"
    #     return f"{range_start}:{range_end}"
    
    # def get_all_values(self):
    #     return self.sheet.get_all_records() 
