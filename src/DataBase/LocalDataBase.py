import pandas as pd
from deepdiff import DeepDiff
import json

class LocalDataBase:
    def __init__(self, path :str) -> None:
        try: 
            self.dataFrame = pd.read_csv(path, encoding='utf-8')
        except Exception as e:
            print ("In read data base file: ",e,'\n')
            self.dataFrame= pd.DataFrame()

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
            # filterData = self.dataFrame.dropna(subset=['Fecha de carga']).replace(pd.NA,"")
            self.dataFrame = self.dataFrame.drop(columns= 'Unnamed: 0').replace(pd.NA,"")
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
    
    def clientInfoConsolidateForCsv(dataFrame: pd.DataFrame, client_id: int) -> dict:
        estados_excluir = {"Cobrado", "Cancelado", "Devuelta", "Cerrado"}

        # Filtrado inicial
        df_cliente = dataFrame[
            (dataFrame["Cliente Id"] == client_id) &
            (~dataFrame["Estado"].isin(estados_excluir))
        ]

        if df_cliente.empty:
            return {}

        # Columnas que querés conservar
        columnas_finales = ["Numero", "Fecha", "Total", "Pagado", "Saldo"]

        resultado = {}

        for marca, grupo in df_cliente.groupby("Marca"):
            # Nos quedamos solo con las columnas seleccionadas
            df_limpio = grupo[columnas_finales].reset_index(drop=True)

            # QUITAR FILAS DUPLICADAS POR NUMERO
            df_limpio = df_limpio.drop_duplicates(subset="Numero")
            
            resultado[marca] = df_limpio

        return resultado

    def isEmpty(self):
        return self.dataFrame.empty

    def compareDataFrames(newDf: pd.DataFrame, oldDf: pd.DataFrame) -> list:
        data = list()
        if not newDf.empty and not oldDf.empty:
            if (len(newDf) == len(oldDf)):
                for i in range(len(newDf)):
                    if not newDf.loc[i].equals(oldDf.loc[i]):
                        _newRow = newDf.iloc[i].to_dict()
                        _newRow = check_instance(_newRow)
                        data.append(_newRow)          
                return data
            
            elif len(newDf) > len(oldDf):
                sizeNewdf = len(newDf)
                for i in range(len(oldDf)):
                        if not newDf.loc[i].equals(oldDf.loc[i]):
                            _newRow = newDf.iloc[i].to_dict()
                            _newRow = check_instance(_newRow)  
                            data.append(_newRow)  

                for j in range(len(oldDf), sizeNewdf):
                    _newRow = newDf.iloc[j].to_dict()
                    _newRow = check_instance(_newRow) 
                    data.append(_newRow)
                return data
        return data
    
    def getDictionaryListFromDf(df :pd.DataFrame) -> list:
        if (len(df)>0):
            listDict = [check_instance(df.iloc[i].to_dict()) for i in range(len(df))]
            return listDict
        else:
            return []
    
    def joinList(oldList: list[dict], newList: list[dict], type: str) ->list[dict]:
        """
        Combina dos listas de diccionarios actualizando la información en el diccionario original.

        Args:
            oldList (list[dict]): Lista original de diccionarios.
            newList (list[dict]): Lista de diccionarios con información actualizada.

        Returns:
            result (list[dict]): Lista de diccionarios combinada y actualizada.
        """
        # Crear un diccionario auxiliar para buscar por clave 'Numero'
        num_dict = {d.get(type, ''): d for d in oldList}
        result_dict= dict()

        # Recorrer la nueva lista y actualizar los diccionarios originales
        for new_dict in newList:
            numero = new_dict.get(type, '')
            if numero in num_dict:
                original_dict = num_dict[numero]
                diff = DeepDiff(original_dict,new_dict).to_json()
                parsed_diff = json.loads(diff)
                if len(parsed_diff)>0:
                    for key,value in parsed_diff['values_changed'].items():
                        split_key = [s.replace("'","").replace(']','') for s in str(key).split("[")]
                        if 'Articulos' in split_key:
                            original_dict['Articulos'][int(split_key[2])][split_key[3]] = value['new_value']
                        else:
                            original_dict[split_key[1]]= value['new_value']
                    result_dict[numero] = original_dict
                else:
                    result_dict[numero] = original_dict
            else:
                result_dict[numero] = new_dict

        result_list = list(result_dict.values())

        return result_list

def check_instance(_newRow: dict):
    for key,value in _newRow.items():
                    if isinstance(value, (int, float, bool)):
                        _newRow[key] = str(value) if str(value)!='nan' else ''
    return _newRow