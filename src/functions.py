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
        print (f"In Google Sheet Error, getDataGs(): {e}")

def checkDbIsEmpty(sheetName = None , db: dict = None) -> bool: 
    if sheetName is None and db is None:
        return True
    else:
        if not sheetName is None and sheetName in db.keys():
            return db[sheetName].empty
        else:
            return all(value.empty for value in db.values())

                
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
        df.to_csv(hs.TEST_OLD_BUY_ORDERS)
    elif sheetName == hs.BILLING:
        df.to_csv(hs.TEST_OLD_BILLING)

def updateFirebase(sheetName):
    def syncData(old_data, new_data, collection_name, group_func, id_field):
        to_update = ld.compareDataFrames(new_data, old_data)
        if len(to_update) > 0:
            list_old = group_func(ld.getDictionaryListFromDf(old_data))
            list_new = group_func(to_update)
            joined_data = ld.joinList(list_old, list_new, id_field)
            for item in joined_data:
                id = item[id_field]
                print(f"{id_field}: {id}")
                print(item, '\n')
                firestore.addDocumentInCollection(collection_name, str(id), item)
            updateLocalDb(sheetName, new_data)
            print(f"Sincronización de {collection_name} finalizada.")
        else:
            print(f"Sin datos en {collection_name} para actualizar.\n")

    if sheetName == hs.ORDERS:
        syncData(ld(hs.TEST_OLD_ORDERS).filterByNaN(), ld(hs.TEST_NEW_ORDERS).filterByNaN(), 'Orders', lambda x: x, 'N° ')
    elif sheetName == hs.BUY_ORDERS:
        syncData(ld(hs.TEST_OLD_BUY_ORDERS).filterByNaN(), ld(hs.TEST_NEW_BUY_ORDERS).filterByNaN(), 'buyOrders', agrupar_por_pedido, 'Pedido Id')
    elif sheetName == hs.BILLING:
        syncData(ld(hs.TEST_OLD_BILLING).filterByNaN(), ld(hs.TEST_NEW_BILLING).filterByNaN(), 'billings', agrupar_por_facturacion, 'Numero')
    else:
        print("No hay datos para sincronizar.\n")

def agrupar_por_facturacion(data):
    return agrupar_por_campo(data, "Numero", ["Orden Id", "Fecha", "Marca", "Total", "Tipo Facturacion", "Fecha recepción", "Fecha Pago"], "Articulos", ["Articulo ", "Color", "Pares", "Importe"])

def agrupar_por_pedido(data):
    return agrupar_por_campo(data, "Pedido Id", ["Orden Id", "Fecha de carga", "Marca", "Plazo de entrega", "Comentarios", "Tipo", "Facturación"], "Articulos", ["Articulo ", "Color", "Entregados", "Pares"])

def agrupar_por_campo(data, id_field, fields, list_field, item_fields):
    grouped_dict = {}

    for row in data:
        id_value = row[id_field]
        cliente_nombre = getFromDb(hs.CLIENTS, "Cliente Id", "Razon Social", row["Cliente Id"])

        if id_value not in grouped_dict:
            grouped_dict[id_value] = {field: row[field] if not pd.isna(row[field]) else "" for field in fields}
            grouped_dict[id_value].update({
                id_field: str(row[id_field]).split('.')[0] if not pd.isna(row[id_field]) else "",
                "Razon Social": cliente_nombre,
                list_field: []
            })

        grouped_dict[id_value][list_field].append({field: str(row[field]).split('.')[0] if not pd.isna(row[field]) else "" for field in item_fields})

    return list(grouped_dict.values())

def getFromDb(name, from_field, to_field, value):
    try:
        if name == hs.CLIENTS:
            db = ld(hs.TEST_NEW_CLIENTS).filterByNaN()
            return db[db[from_field] == int(float(value))][to_field]._values[0]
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
