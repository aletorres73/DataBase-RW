from DataBase.LocalDataBase import LocalDataBase as ld
from DataBase.GoogleSheets import GoogleSheet as gs
from DataBase.firebase import firebase as fb
import pandas as pd
import headers as hs

firestore = fb(hs.PATH_AUTH_FIREBASE)
dataBaseList = [hs.R_CLIENTS,hs.R_ORDERS,hs.R_BUY_ORDERS]
nameSheets = [hs.CLIENTS, hs.ORDERS, hs.BUY_ORDERS, hs.BILLING, hs.PAYMENTS]

def init():
    db = dict()
    for name in nameSheets:
        if name == hs.CLIENTS:
            db[name] = ld(hs.TEST_OLD_CLIENTS).filterByNaN()
        elif name == hs.ORDERS:
            db[name] = ld(hs.TEST_OLD_ORDERS).filterByNaN()
        elif name == hs.BUY_ORDERS:
            db[name] = ld(hs.TEST_OLD_BUY_ORDERS).filterByNaN()
        elif name == hs.BILLING:
            db[name] = ld(hs.TEST_OLD_BILLING).filterByNaN()
        elif name == hs.PAYMENTS:
            db[name] = ld(hs.TEST_OLD_PAYMENTS).filterByNaN()
    return db
            
def getDataGs():
    try:
        dbAux= dict()
        print('Descargando...\n')
        sheets = gs(hs.JSON_FILE, hs.DOCUMENT, sheet = 'allSheets').getAllSheets()
        dbAux[hs.CLIENTS] = sheets[0]
        dbAux[hs.ORDERS] = sheets[1]
        dbAux[hs.BUY_ORDERS] = sheets[2]
        dbAux[hs.BILLING] = sheets[3]
        # dbAux[PAYMENTS] = sheets[4]
        return dbAux

    except Exception as e:
        print (f"Error: {e}")

def checkDbIsEmpty(sheetName = None , db: dict = None) -> bool: 
    if sheetName is None:
        return all(value.empty for value in db.values())
    else:
        if sheetName in db.keys():
            return db[sheetName].empty
        else:
            raise ValueError(f"Sheet '{sheetName}' not found in dbLocal")
                
# def printDb(sheetName):
#     print(dbLocal[sheetName],'\n')

def saveLocalDb (db: dict = None):
    try:
        db[hs.CLIENTS].to_csv(hs.TEST_NEW_CLIENTS)
        db[hs.ORDERS].to_csv(hs.TEST_NEW_ORDERS)
        db[hs.BUY_ORDERS].to_csv(hs.TEST_NEW_BUY_ORDERS)
        db[hs.BILLING].to_csv(hs.TEST_NEW_BILLING)
        #dbLocal[PAYMENTS].to_csv(R_PAYMENTS)}
    except Exception as e:
        print (f"In saveLocalDb: {e}")    

def updateLocalDb(sheetName, df : pd.DataFrame):
    if sheetName == hs.ORDERS:
        df.to_csv(hs.TEST_OLD_ORDERS)
    elif sheetName == hs.BUY_ORDERS:
        df.to_csv(hs.TEST_NEW_BUY_ORDERS)
    elif sheetName == hs.BILLING:
        df.to_csv(hs.TEST_OLD_BILLING)

def updateFirebase(sheetName):
    if sheetName == hs.ORDERS:
        old_df = ld(hs.TEST_OLD_ORDERS).filterByNaN()
        new_df = ld(hs.TEST_NEW_ORDERS).filterByNaN()
        # to_update = ld.compareDataFrames(new_df, old_df)

        ##Tratar de obtener los diccionarios a partir de algún metodo en LocalDataBase

        if not (len(to_update)>0):
            for i in range(len(to_update)):
                _data = ld.getDiccionaryFromRow(i, to_update)
                print(_data,'\n')
                firestore.addDocumentInCollection('Orders', _data['N° '], _data)
            # updateLocalDb(sheetName,df)
            print("Sincronización de pedidos finalizada.")
        else:
            print("Sin datos en ordenes para actualizar.\n")

    elif sheetName == hs.BUY_ORDERS:
        old_df = ld(hs.TEST_OLD_BUY_ORDERS).filterByNaN()
        new_df = ld(hs.TEST_NEW_BUY_ORDERS).filterByNaN()
        to_update = ld.compareDataFrames(new_df, old_df)
        list_old_data = ld.getDictionaryListFromDf(old_df)

        if (len(to_update)>0): 
            list_old_billings = agrupar_por_pedido(list_old_data)
            list_new_billngs = agrupar_por_pedido(to_update)
            joined_data = ld.joinListBilling(list_old_billings, list_new_billngs)

            for buyOrder in joined_data:
                id = buyOrder['Pedido Id']
                print(f"Pedido Id: {id}")
                print(buyOrder,'\n')
                # firestore.addDocumentInCollection('buyOrders',str(id), buyOrder)
            # updateLocalDb(sheetName,df)
            print("Sincronización de pedidos finalizada.")
        else:
            print("Sin datos en pedidos para actualizar.\n")

    elif sheetName == hs.BILLING:
        old_df = ld(hs.TEST_OLD_BILLING).filterByNaN()
        new_df = ld(hs.TEST_NEW_BILLING).filterByNaN()
        to_update = ld.compareDataFrames(new_df, old_df)
        list_old_data = ld.getDictionaryListFromDf(old_df)
        
        if (len(to_update)>0): 
            list_old_billings = agrupar_por_facturacion(list_old_data)
            list_new_billngs = agrupar_por_facturacion(to_update)
            joined_data = ld.joinListBilling(list_old_billings, list_new_billngs)
        
            for billing in joined_data:
                id = billing['Numero']
                print(f"Número: {id}")
                print(billing,'\n')
                # firestore.addDocumentInCollection('billings',str(id), billing)
            # updateLocalDb(sheetName,df)
            print("Sincronización de facturación finalizada.")
        else:
            print("Sin datos en facturazión para actualizar.\n")
        
    else:
        print("No hay datos para sincronizar.\n")

def agrupar_por_facturacion(data):
    billing_dict = {}  # Diccionario para agrupar por Pedido Id

    for row in data:
        billing_number = row["Numero"]
        cliente_nombre = getFromDb(hs.CLIENTS ,"Cliente Id", "Razon Social", row["Cliente Id"])
        type_doc = row["Tipo Facturacion"]

        # Crear un nuevo diccionario para este pedido si aún no existe
        if billing_number not in billing_dict:
            billing_dict[billing_number] = {
                "Numero": str(row["Numero"]).split('.')[0] if not pd.isna(row["Numero"]) else "",
                "Orden": row["Orden Id"] if not pd.isna(row["Orden Id"]) else "",
                "Fecha": row["Fecha"] if not pd.isna(row["Fecha"]) else "",
                "Razon Social": cliente_nombre,
                "Marca": row["Marca"] if not pd.isna(row["Marca"]) else "",
                "Total": row["Total"] if not pd.isna(row["Total"]) else "",
                "Tipo Facturacion": type_doc  if not pd.isna(type_doc) else "",
                "Fecha recepción": row["Fecha recepción"] if not pd.isna(row["Fecha recepción"]) else "",
                "Fecha Pago": row["Fecha Pago"] if not pd.isna(row["Fecha Pago"]) else "",
                "Articulos": []  # Lista para almacenar los detalles de los artículos
            }

        # Agregar detalles del artículo a la lista correspondiente
        articulo = f"articulo{len(billing_dict[billing_number]['Articulos']) + 1}"
        billing_dict[billing_number]["Articulos"].append({
            articulo: str(row["Articulo "]) if not pd.isna(row["Articulo "]) else "",
            "Color": row["Color"] if not pd.isna(row["Color"]) else "",
            "Pares": str(row["Pares"]).split('.')[0] if not pd.isna(row["Pares"]) else "",
            "Importe": row["Importe"] if not pd.isna(row["Importe"]) else ""
        })
        
    # Convertir el diccionario en una lista de diccionarios
    billing_list = list(billing_dict.values())
    return billing_list

    
def agrupar_por_pedido(data):
    pedidos_dict = {}  # Diccionario para agrupar por Pedido Id

    for row in data:
        pedido_id = row["Pedido Id"]
        cliente_nombre = getFromDb(hs.CLIENTS ,"Cliente Id", "Razon Social", row["Cliente Id"])

        # Crear un nuevo diccionario para este pedido si aún no existe
        if pedido_id not in pedidos_dict:
            pedidos_dict[pedido_id] = {
                "Pedido Id": str(row["Pedido Id"]).split('.')[0] if not pd.isna(row["Pedido Id"]) else "",
                "Orden": row["Orden Id"] if not pd.isna(row["Orden Id"]) else "",
                "Fecha de carga": row["Fecha de carga"] if not pd.isna(row["Fecha de carga"]) else "",
                "Razon Social": cliente_nombre,
                "Marca": row["Marca"] if not pd.isna(row["Marca"]) else "",
                "Plazo de entrega": row["Plazo de entrega"] if not pd.isna(row["Plazo de entrega"]) else "",
                "Comentarios": row["Comentarios"] if not pd.isna(row["Comentarios"]) else "",
                "Tipo": row["Tipo"] if not pd.isna(row["Tipo"]) else "",
                "Facturación": row["Facturación"] if not pd.isna(row["Facturación"]) else "",
                "Articulos": []  # Lista para almacenar los detalles de los artículos
            }

        # Agregar detalles del artículo a la lista correspondiente
        articulo = f"articulo{len(pedidos_dict[pedido_id]['Articulos']) + 1}"
        pedidos_dict[pedido_id]["Articulos"].append({
            articulo: str(row["Articulo "]) if not pd.isna(row["Articulo "]) else "",
            "Color": row["Color"] if not pd.isna(row["Color"]) else "",
            "Entregados": str(row["Entregados"]).split('.')[0] if not pd.isna(row["Entregados"]) else "",
            "Pares": str(row["Pares"]).split('.')[0] if not pd.isna(row["Pares"]) else ""
        })
    # Convertir el diccionario en una lista de diccionarios
    lista_pedidos = list(pedidos_dict.values())
    return lista_pedidos

def getFromDb(name, from_field, to_field, value):
    try:
        if name == hs.CLIENTS:
            db = ld(hs.TEST_NEW_CLIENTS).filterByNaN()
            return db[db[from_field] == int(value)][to_field]._values[0]
    except Exception as e:
        print("Error in getFromDb:" ,e)    

def consolidateInfoClient(df):
    global nameClient
    global ordersClient
    nameClient, ordersClient = ld.clientInfoConsolidateForCsv(df)
    # for i in range(len(nameClient)):
    #     dfClient = pd.DataFrame(dataClient[nameClient[i]])
    #     print(dfClient)
    #     for row in dfClient.iterrows():
    #         print(row)

def showInfoClient():
    optionList = dict()

    for i in range(len(nameClient)):
        print(nameClient[i], ":", i)
        optionList[str(i)] = nameClient[i]  # Agregar la entrada al diccionario
    option = input("\nIngrese una opción o presione 'q' para salir.\n")

    while(option != "q"):
        if option in optionList:
            print("La opción elegida es: ", optionList[option],"\n  Ordenes de pedidos:\n"
                  , ordersClient[optionList[option]])
            print("Presione 'q' para volver al inicio o elija otro cliente para ver la información disponible.\n")
        else:
            print("Entrada no válida\n")
        option = input("Ingrese una opción : ")
