import pandas as pd
import csv

class LocalDataBase:
    def __init__(self, path :str) -> None:
        try: 
            self.dataFrame = pd.read_csv(path, encoding='utf-8')
        except Exception as e:
            print ("In read data base file: ",e)

    def printData (self):
        print(self.dataFrame)

    def deleteRow(self, index: int):
        self.dataFrame = self.dataFrame.drop(self.dataFrame.index[index])
    
    def filterByName(self, name: str):
        filterData = pd.DataFrame()
        for i in range(len(self.dataFrame)):
            if self.dataFrame.iloc[i]['Razón Social'] == name:
                 filterData = pd.concat([filterData, self.dataFrame.loc[[i]]])
        print(filterData)
    
    def filterByNaN(self):
        filterData = self.dataFrame.dropna(subset=['Fecha de carga'])
        self.dataFrame = filterData
        print(self.dataFrame)

    def getDiccionaryFromRow(self, index, df=None):
        if df is None:
            if index not in self.dataFrame.index:
                return "Indice no válido"
            row = self.dataFrame.iloc[index].fillna("").astype(str)
            diccionary =  row.to_dict()
            return diccionary
        else:
            if index not in df.index:
                return "Indice no válido"
            diccionary =  df.iloc[index].to_dict()
            return diccionary
    
    def getSize(self):
        return len(self.dataFrame)
    
    def clientInfoConsolidate(self):
        dictClient = {}
        for _, row in self.dataFrame.iterrows():
            clientName = row['Razón Social']
            
            if clientName not in dictClient:
                dictClient[clientName] = pd.DataFrame(columns=self.dataFrame.columns)

            fila_df = pd.DataFrame([row])
            dictClient[clientName] = pd.concat([dictClient[clientName], fila_df], ignore_index=True)
        
        finalResult = {clientName: datos.reset_index(drop=True) for clientName, datos in dictClient.items()}
       
        for i in range(len(finalResult)):
            keys = list(finalResult.keys()) 
            # print('\n', keys[i],'\n',finalResult[keys[i]])

        return keys,finalResult

# prueba = LocalDataBase(r'C:\Users\aleln\OneDrive\Escritorio\MDCShoes\gestion de clientes y seguimiento de pedidos - pedidos y cobranzas.csv')
# prueba.filterByNaN()
# key , data = prueba.clientInfoConsolidate()

# print('\n',data['Fransico Romero'].iloc[0])
