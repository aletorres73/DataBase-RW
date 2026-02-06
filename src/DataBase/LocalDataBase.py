import pandas as pd
from deepdiff import DeepDiff
import json
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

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
        # estados_excluir = {"Cobrado", "Cancelado", "Devuelta", "Cerrado"}

        # Filtrado inicial
        df_cliente = dataFrame[
            (dataFrame["Cliente Id"] == client_id) & (dataFrame["Saldo"] != "$0.00")
            # &
            # (~dataFrame["Estado"].isin(estados_excluir))
        ]

        if df_cliente.empty:
            return {}

        # Columnas que querés conservar
        columnas_finales = ["Numero", "Fecha", "Total", "Pagado", "Saldo"]

        resultado = {}

        for marca, grupo in df_cliente.groupby("Marca"):
            # Nos quedamos solo con las columnas seleccionadas
            df_limpio = grupo[columnas_finales].copy().reset_index(drop=True)

            # QUITAR FILAS DUPLICADAS POR NUMERO
            df_limpio = df_limpio.drop_duplicates(subset="Numero")
            
            # CONVERTIR COLUMNAS NUMÉRICAS
            # Primero limpiar strings de formato monetario
            def clean_currency(value):
                if pd.isna(value):
                    return 0.0
                if isinstance(value, (int, float)):
                    return float(value)
                if isinstance(value, str):
                    # Remover $, comas, espacios
                    cleaned = str(value).replace('$', '').replace(',', '').strip()
                    try:
                        return float(cleaned)
                    except:
                        return 0.0
                return 0.0
            
            df_limpio["Total"] = df_limpio["Total"].apply(clean_currency)
            df_limpio["Pagado"] = df_limpio["Pagado"].apply(clean_currency)
            df_limpio["Saldo"] = df_limpio["Saldo"].apply(clean_currency)
            
            # Ordenar por fecha si es posible
            if not df_limpio["Fecha"].empty:
                # Intentar convertir a datetime para ordenar
                try:
                    df_limpio["Fecha_temp"] = pd.to_datetime(df_limpio["Fecha"], errors='coerce', dayfirst=True)
                    df_limpio = df_limpio.sort_values("Fecha_temp")
                    df_limpio = df_limpio.drop(columns=["Fecha_temp"])
                except:
                    pass
            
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

def consolidatePaymentsByMarcaYFecha(dataFrame: pd.DataFrame, marca: str, 
                                     dia_inicio: int = 20, dia_fin: int = 21) -> dict:
    """
    Procesa un DataFrame de pagos filtrando por marca y rango de fechas (días 20-21 de cada mes).
    Devuelve un diccionario jerárquico: Marca → Segmento → Tipo → DataFrame
    
    Args:
        dataFrame: DataFrame con los datos de pagos
        marca: Nombre de la marca a filtrar
        dia_inicio: Día de inicio del rango (default: 20)
        dia_fin: Día de fin del rango (default: 21)
        
    Returns:
        dict: Diccionario con estructura Marca→Segmento→Tipo→DataFrame
    """
    
    # Columnas que necesitamos mantener
    columnas_requeridas = [
        "Fecha", 
        "Razón social", 
        "Remito", 
        "Tipo", 
        "Monto pagado", 
        "Segmentos", 
        "Adcom"
    ]
    
    # Verificar que las columnas necesarias existan en el DataFrame
    columnas_disponibles = dataFrame.columns.tolist()
    columnas_faltantes = [col for col in columnas_requeridas if col not in columnas_disponibles]
    
    if columnas_faltantes:
        raise ValueError(f"Columnas faltantes en el DataFrame: {columnas_faltantes}")
    
    # 1. FILTRAR POR MARCA
    # Buscar el nombre correcto de la columna de marca
    posibles_nombres_marca = ["Marca", "marca", "MARCA", "Brand", "brand", "Maca"]
    nombre_columna_marca = None
    
    for nombre in posibles_nombres_marca:
        if nombre in dataFrame.columns:
            nombre_columna_marca = nombre
            break
    
    if nombre_columna_marca is None:
        raise ValueError("No se encontró columna 'Marca' en el DataFrame")
    
    # Aplicar filtro de marca (case-insensitive)
    df_filtrado = dataFrame[
        dataFrame[nombre_columna_marca].astype(str).str.strip().str.lower() == marca.strip().lower()
    ].copy()
    
    if df_filtrado.empty:
        print(f"⚠️ No se encontraron datos para la marca: {marca}")
        return {}
    
    print(f"✅ Datos iniciales para marca '{marca}': {len(df_filtrado)} registros")
    
    # 2. FILTRAR POR RANGO DE FECHAS (DÍAS 20-21 DE CADA MES)
    def parse_fecha(valor):
        """Convierte string a datetime o retorna NaT si no es posible"""
        if pd.isna(valor):
            return pd.NaT
        if isinstance(valor, (datetime, pd.Timestamp)):
            return valor
        if isinstance(valor, str):
            for fmt in ["%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d", "%m/%d/%Y", "%d/%m/%y"]:
                try:
                    return datetime.strptime(valor, fmt)
                except:
                    continue
        return pd.NaT
    
    # Crear columna temporal con fechas parseadas
    df_filtrado["Fecha_parsed"] = df_filtrado["Fecha"].apply(parse_fecha)
    
    # Filtrar por días 20-21 de cada mes
    def es_dia_20_21(fecha):
        """Verifica si la fecha está entre los días 20 y 21 (inclusive)"""
        if pd.isna(fecha):
            return False
        return dia_inicio <= fecha.day <= dia_fin
    
    df_filtrado = df_filtrado[df_filtrado["Fecha_parsed"].apply(es_dia_20_21)]
    
    if df_filtrado.empty:
        print(f"⚠️ No hay datos para la marca '{marca}' en los días {dia_inicio}-{dia_fin} de cada mes")
        return {}
    
    print(f"✅ Datos después de filtrar días {dia_inicio}-{dia_fin}: {len(df_filtrado)} registros")
    
    # Eliminar columna temporal
    df_filtrado = df_filtrado.drop(columns=["Fecha_parsed"])
    
    # 3. LIMPIEZA Y NORMALIZACIÓN
    # Mantener solo las columnas requeridas
    df_filtrado = df_filtrado[columnas_requeridas].copy()
    
    # Convertir Monto pagado a numérico
    def clean_currency(value):
        if pd.isna(value):
            return 0.0
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, str):
            # Remover $, comas, espacios
            cleaned = str(value)
            cleaned = cleaned.replace('$', '').replace(',', '').strip()
            try:
                return float(cleaned)
            except ValueError:
                import re
                numbers = re.findall(r"[-+]?\d*\.\d+|\d+", cleaned)
                if numbers:
                    try:
                        return float(numbers[0])
                    except:
                        return 0.0
                return 0.0
        return 0.0
    
    df_filtrado["Monto pagado"] = df_filtrado["Monto pagado"].apply(clean_currency)
    
    # Normalizar Segmentos (llenar valores nulos)
    df_filtrado["Segmentos"] = df_filtrado["Segmentos"].fillna("SIN SEGMENTO")
    
    # Ordenar por fecha
    try:
        df_filtrado["Fecha_temp"] = df_filtrado["Fecha"].apply(parse_fecha)
        df_filtrado = df_filtrado.sort_values("Fecha_temp")
        df_filtrado = df_filtrado.drop(columns=["Fecha_temp"])
    except:
        pass
    
    # 4. AGRUPACIÓN JERÁRQUICA
    # Agregar columna Marca al DataFrame filtrado
    df_filtrado["Marca"] = marca
    
    # Crear diccionario jerárquico
    resultado = {}
    
    # Inicializar diccionario para la marca
    marca_dict = {}
    
    # Agrupar por Segmento
    for segmento, grupo_segmento in df_filtrado.groupby("Segmentos"):
        segmento_dict = {}
        
        # Agrupar por Tipo dentro de cada Segmento
        for tipo, grupo_tipo in grupo_segmento.groupby("Tipo"):
            # Crear DataFrame con las columnas requeridas (sin Marca y Segmentos)
            df_tipo = grupo_tipo.drop(columns=["Marca", "Segmentos"]).reset_index(drop=True)
            
            # Ordenar por fecha dentro de cada tipo
            if not df_tipo["Fecha"].empty:
                try:
                    df_tipo["Fecha_temp"] = df_tipo["Fecha"].apply(parse_fecha)
                    df_tipo = df_tipo.sort_values("Fecha_temp")
                    df_tipo = df_tipo.drop(columns=["Fecha_temp"])
                except:
                    pass
            
            segmento_dict[tipo] = df_tipo
        
        # Ordenar segmento_dict por clave (nombre del tipo)
        segmento_dict = dict(sorted(segmento_dict.items()))
        marca_dict[segmento] = segmento_dict
    
    # Ordenar marca_dict por clave (nombre del segmento)
    marca_dict = dict(sorted(marca_dict.items()))
    resultado[marca] = marca_dict
    
    return resultado
