from DataBase.LocalDataBase import LocalDataBase as ld
from DataBase.GoogleSheets import GoogleSheet as gs
from DataBase.firebase import firebase as fb
import os
import pandas as pd
from dotenv import load_dotenv

load_dotenv()   

R_ORDERS = os.environ.get('R_ORDERS')
R_CLIENTS = os.environ.get('R_CLIENTS')
R_BUY_ORDERS = os.environ.get('R_BUY_ORDERS')
R_BILLING = os.environ.get('R_BILLING')
R_PAYMENTS = os.environ.get('R_PAYMENTS')

ORDERS = os.environ.get('SHEET_ORDERS')
BUY_ORDERS = os.environ.get('SHEET_BUY_ORDERS')
CLIENTS = os.environ.get('SHEET_CLIENTS')
BILLING = os.environ.get('SHEET_BILLING')
PAYMENTS = os.environ.get('SHEET_PAYMENTS')

JSON_FILE = os.environ.get('JSON_FILE')
DOCUMENT = os.environ.get('DOCUMENT_NAME')

PATH_AUTH_FIREBASE = os.environ.get('PATH_AUTH_FIREBASE')

firestore = fb(PATH_AUTH_FIREBASE)
dataBaseList = [R_CLIENTS,R_ORDERS,R_BUY_ORDERS]
nameSheets = [CLIENTS, ORDERS, BUY_ORDERS, BILLING, PAYMENTS]
dbLocal = dict()

def init():
     for name in nameSheets:
        if name == CLIENTS:
            dbLocal[name] = ld(R_CLIENTS).filterByNaN()
        elif name == ORDERS:
            dbLocal[name] = ld(R_ORDERS).filterByNaN()
        elif name == BUY_ORDERS:
            dbLocal[name] = ld(R_BUY_ORDERS).filterByNaN()
        elif name == BILLING:
            dbLocal[name] = ld(R_BILLING).filterByNaN()
        elif name == PAYMENTS:
            dbLocal[name] = ld(R_PAYMENTS).filterByNaN()
            
def getDataGs():
    global dbLocal
    try:
        dbAux= dict()
        print('Descargando...\n')
        sheets = gs(JSON_FILE, DOCUMENT, sheet = 'allSheets')
        aux = sheets.getAllSheets()
        dbAux[CLIENTS] = aux[0]
        dbAux[ORDERS] = aux[1]
        dbAux[BUY_ORDERS] = aux[2]
        dbAux[BILLING] = aux[3]
        # dbAux[PAYMENTS] = aux[4]
        dbLocal = dbAux

    except Exception as e:
        print (f"Error: {e}")

def checkDbIsEmpty(sheetName= None):
    if sheetName is None:
        return all(value.empty for value in dbLocal.values())
    else:
        if sheetName in dbLocal:
            return dbLocal[sheetName].empty
        else:
            raise ValueError(f"Sheet '{sheetName}' not found in dbLocal")

                
def printDb(sheetName):
    print(dbLocal[sheetName],'\n')

def saveLocalDb ():
    print("Creando una copia local de los datos...\n")
    dbLocal[CLIENTS].to_csv(R_CLIENTS)
    dbLocal[ORDERS].to_csv(R_ORDERS)
    dbLocal[BUY_ORDERS].to_csv(R_BUY_ORDERS)
    dbLocal[BILLING].to_csv(R_BILLING)
    #dbLocal[PAYMENTS].to_csv(R_PAYMENTS)

def updateFirebase(sheetName):
    if sheetName == 'Ordenes':
        print("Sincronizando datos de ordenes en firestore...\n")
        for i in range(len(dbLocal[sheetName].index)):
            _data = ld.getDiccionaryFromRow(i, dbLocal[sheetName])
            print(_data,'\n')
            firestore.addDocumentInCollection('Orders', _data['N° '], _data)
        print("Sincronización de pedidos finalizada.")

    elif sheetName == 'Pedidos':
        print("Sincronizando datos de pedidos en firestore...\n")
        list_aux = list()
        for i in range(len(dbLocal[sheetName].index)):
            _data = ld.getDiccionaryFromRow(i, dbLocal[sheetName])
            list_aux.append(_data)
        list_buyOrders = agrupar_por_pedido(list_aux)

        for buyOrder in list_buyOrders:
            id = buyOrder['Pedido Id']
            print(f"Pedido Id: {id}")
            print(buyOrder,'\n')
            firestore.addDocumentInCollection('buyOrders',str(id), buyOrder)

        print("Sincronización de pedidos finalizada.")

    elif sheetName == 'Facturacion':
        print("Sincronizando datos de facturación en firestore...\n")
        list_aux = list()
        for i in range(len(dbLocal[sheetName].index)):
            _data = ld.getDiccionaryFromRow(i, dbLocal[sheetName])
            list_aux.append(_data)
        list_billings = agrupar_por_facturacion(list_aux)

        for billing in list_billings:
            id = billing['Numero']
            print(f"Número: {id}")
            print(billing,'\n')
            firestore.addDocumentInCollection('billings',str(id), billing)

        print("Sincronización de facturación finalizada.")
    else:
        print("No hay datos para sincronizar.\n")

def agrupar_por_facturacion(data):
    billing_dict = {}  # Diccionario para agrupar por Pedido Id

    for row in data:
        billing_number = row["Numero"]
        cliente_nombre = getFromDb(CLIENTS ,"Cliente Id", "Razon Social", row["Cliente Id"])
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
        cliente_nombre = getFromDb(CLIENTS ,"Cliente Id", "Razon Social", row["Cliente Id"])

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

def getFromDb(dB, from_field, to_field, value):
    try:
        df = dbLocal[dB]
        return df[df[from_field] == value][to_field]._values[0]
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
