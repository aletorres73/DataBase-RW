import gspread
import pandas as pd

class GoogleSheet:
    def __init__(self,file_name, document, **kwargs):
        self.gc = gspread.service_account(filename=file_name)
        self.document = self.gc.open(document)
        
        if kwargs['sheet'] == 'allSheets':
            self.sheets = self.document.worksheets()
        else:
            for _,value in kwargs.items():
                self.sheet = self.document.worksheet(value)

    def read_data(self, range): #range = "A1:E1". Data devolvera un array de la fila 1 desde la columna A hasta la E
        data = self.sheet.get(range)
        return data

    def read_data_by_uid(self, uid):
        data = self.sheet.get_all_records()
        df = pd.DataFrame(data)
        print(df)
        filtered_data = df[df['uid'] == uid]
        return filtered_data #devuelve un data frame de una tabla, de dos filas siendo la primera las cabeceras de las columnas y la segunda los valores filtrados para acceder a un valor en concreto df["nombre"].to_string()
    
    def write_data(self, range, values): #range ej "A1:V1". values must be a list of list
        self.sheet.update(range, values)

    def write_data_by_uid(self, uid, values): 
        # Find the row index based on the UID
        cell = self.sheet.find(uid)
        row_index = cell.row
        # Update the row with the specified values
        self.sheet.update(f"A{row_index}:E{row_index}", values)

    def get_last_row_range(self):   
        last_row = len(self.sheet.get_all_values()) + 1
        data = self.sheet.get_values()
        range_start = f"A{last_row}"
        range_end = f"{chr(ord('A') + len(data[0]) - 1)}{last_row}"
        return f"{range_start}:{range_end}"
    
    def get_all_values(self):
        #self.sheet.get_all_values () # this return a list of list, so the get all records is easier to get values filtering
        return self.sheet.get_all_records() # this return a list of dictioraies so the key is the name column and the value is the value for that particular column
    
    def getDf(self,sheet_name): 
        if(sheet_name == 'Ordenes'):
            values = self.read_data("A:W")
            df = pd.DataFrame(values[1:],columns=values[0])
            df['Fecha de carga'] = df['Fecha de carga'].replace('', pd.NA)
            df = df.dropna(subset='Fecha de carga')
            return df
        
        elif(sheet_name == 'Pedidos'):
            values = self.read_data("A:K")
            df = pd.DataFrame(values[1:],columns=values[0])
            return df
        else:
            print("GS :No hay información en la hoja de trabajo\n")
            return pd.DataFrame()
    
    def getAllSheets(self):
        listSheets = list()
        for i in range(len(self.sheets)):
            title = self.sheets[i].title
            sheet = self.sheets[i]

            if(title == 'Ordenes'):
                values = sheet.get("A:W")
                df = pd.DataFrame(values[1:],columns=values[0])
                df['Fecha de carga'] = df['Fecha de carga'].replace('', pd.NA)
                df = df.dropna(subset='Fecha de carga')
                listSheets.append(df)

            elif(title == 'Pedidos'):
                values = sheet.get("A:M")
                df = pd.DataFrame(values[1:],columns=values[0])
                listSheets.append(df)

            elif(title == 'Clientes'):
                values = sheet.get("A:L")
                df = pd.DataFrame(values[1:],columns=values[0])
                listSheets.append(df)
            
            elif(title == 'Facturacion'):
                values = sheet.get("A:K")
                df = pd.DataFrame(values[1:],columns=values[0])
                listSheets.append(df)

            elif(title == 'Registro de pagos'):
                values = sheet.get("A:L")
                df = pd.DataFrame(values[1:],columns=values[0])
                listSheets.append(df)

        return listSheets            
