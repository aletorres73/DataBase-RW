import pandas as pd

class LocalDataBase:
    def __init__(self, path :str) -> None:
        try: 
            self.dataFrame = pd.read_csv(path, encoding='utf-8')
        except Exception as e:
            print ("In read data base file: ",e,'\n')
            self.dataFrame= pd.DataFrame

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
        if(self.dataFrame.empty):
            return self.dataFrame
        else:
            filterData = self.dataFrame.dropna(subset=['Fecha de carga']).replace(pd.NA,"")
            self.dataFrame = filterData.drop(columns= 'Unnamed: 0')
            return self.dataFrame

    def getDiccionaryFromRowLocal(self, index, df=None):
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
    
    def getDiccionaryFromRow(index, df):
        if index not in df.index:
            return "Indice no válido"
        diccionary =  df.iloc[index].to_dict()
        return diccionary
    
    def getSize(self):
        return len(self.dataFrame)
    
    def clientInfoConsolidateForFirebase(dataFrame):
        dictClient = {}
        for _, row in dataFrame.iterrows():
            clientName = row['Razón Social'] 
            if clientName not in dictClient:
                dictClient[clientName] = pd.DataFrame(columns=dataFrame.columns)

            fila_df = pd.DataFrame([row])
            if not fila_df.empty and fila_df.notnull().any().any():
                dictClient[clientName] = pd.concat([dictClient[clientName], fila_df], ignore_index=True)

        finalResult = {clientName: datos.reset_index(drop=True) for clientName, datos in dictClient.items()}
       
        for i in range(len(finalResult)):
            keys = list(finalResult.keys()) 
        return keys,finalResult
    
    def clientInfoConsolidateForCsv(dataFrame: pd.DataFrame):
        #revisar el ingreso de datos del data frame, quiza halla que cambiar y obtener una [[]]
        ordersByClient = {}
        for _, row in dataFrame.iterrows():
            clientName = row['Razón Social'] 
            if clientName not in ordersByClient:
                ordersByClient[clientName] = pd.DataFrame(columns=dataFrame.columns)

            fila_df = pd.DataFrame([row])
            if not fila_df.empty and fila_df.notnull().any().any():
                ordersByClient[clientName] = pd.concat([ordersByClient[clientName], fila_df], ignore_index=True)

        finalResult = {clientName: datos.reset_index(drop=True) for clientName, datos in ordersByClient.items()}

        return list(finalResult.keys()),dict(finalResult)
    
    def isEmpty(self):
        return self.dataFrame.empty