from DataBase.LocalDataBase import LocalDataBase as ld
from DataBase.GoogleSheets import GoogleSheet as gs
from DataBase.firebase import firebase as fb
import os

R_ORDERS = os.environ.get('R_ORDERS')
R_CLIENTS = os.environ.get('R_CLIENTS')
R_BUY_ORDERS = os.environ.get('R_BUY_ORDERS')

ORDERS = os.environ.get('SHEET_ORDERS')
BUY_ORDERS = os.environ.get('SHEET_BUY_ORDERS')
CLIENTS = os.environ.get('SHEET_CLIENTS')

JSON_FILE = os.environ.get('JSON_FILE')
DOCUMENT = os.environ.get('DOCUMENT_NAME')

PATH_AUTH_FIREBASE = os.environ.get('PATH_AUTH_FIREBASE')

firestore = fb(PATH_AUTH_FIREBASE)
dataBaseList = [R_CLIENTS,R_ORDERS,R_BUY_ORDERS]
nameSheets = [CLIENTS, ORDERS, BUY_ORDERS]
dbLocal = dict()

def init():
    for name in nameSheets:
        if name == CLIENTS:
            dbLocal[name] = ld(R_CLIENTS).filterByNaN()
        elif name == ORDERS:
            dbLocal[name] = ld(R_ORDERS).filterByNaN()
        elif name == BUY_ORDERS:
            dbLocal[name] = ld(R_BUY_ORDERS).filterByNaN()

def getDataGs(sheetName):
    try:
        print('Descargando...\n')
        sheets = gs(JSON_FILE, DOCUMENT, sheet = sheetName)
        if sheetName == 'allSheets':
            dbAux= dict()
            aux = sheets.getAllSheets()
            dbAux[CLIENTS] = aux[0]
            dbAux[ORDERS] = aux[1]
            dbAux[BUY_ORDERS] = aux[2]
            dbLocal = dbAux
        else:
            if sheetName == CLIENTS:
                dbLocal[CLIENTS] = sheets.getDf(sheetName)
            elif sheetName == ORDERS:
                dbLocal[ORDERS] = sheets.getDf(sheetName)
            elif sheetName == BUY_ORDERS:
                dbLocal[BUY_ORDERS] = sheets.getDf(sheetName)
    except Exception as e:
        print (f"Error: {e}")
        dbLocal = dict()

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

def importToFirebase(NAME, data):
    try:
        if data.empty:
            print("No hay datos provenientes de google sheets...\n")
        else:   
            saveLocalDb(data)
            print("Base de datos local sincronizada con google sheets.\n")
            updateFirebase(firestore, data, sheetName= NAME)
            return data
    except Exception as e:
        print("No hay datos provenientes de Google Sheets...\n", e)

def updateFirebase(firestore , data, sheetName):
    if sheetName == 'Ordenes':
        print("Sincronizando datos de ordenes en firestore...\n")
        for i in range(len(data.index)):
            _data = ld.getDiccionaryFromRow(i, data)
            print(_data,'\n')
            # payState = data['Estado de cobranza']
            # if payState == 'Cobrado' or payState == 'Cerrado' or payState == 'Cancelado': 
            firestore.addDocumentInCollection('Orders', _data['N° '], _data)
        print("Sincronización de pedidos finalizada.")

    elif sheetName == 'Pedidos':
        print("Sincronizando datos de pedidos en firestore...\n")
        list_aux = list()
        for i in range(len(data.index)):
            _data = ld.getDiccionaryFromRow(i, data)
            list_aux.append(_data)
        list_buyOrders = agrupar_por_pedido(list_aux)

        for buyOrder in list_buyOrders:
            id = buyOrder['Pedido Id']
            print(f"Pedido Id: {id}\n")
            print(buyOrder,'n')
            firestore.addDocumentInCollection('buyOrders',id, buyOrder)
        print("Sincronización de pedidos finalizada.")

def agrupar_por_pedido(data):
    pedidos_dict = {}  # Diccionario para agrupar por Pedido Id

    for row in data:
        pedido_id = row["Pedido Id"]

        # Crear un nuevo diccionario para este pedido si aún no existe
        if pedido_id not in pedidos_dict:
            pedidos_dict[pedido_id] = {
                "Pedido Id": row["Pedido Id"],
                "Orden Id": row["Orden Id"],
                "Fecha de carga": row["Fecha de carga"],
                "Cliente Id": row["Cliente Id"],
                "Marca": row["Marca"],
                "Plazo de entrega": row["Plazo de entrega"],
                "Comentarios": row["Comentarios"],
                "Articulos": []  # Lista para almacenar los detalles de los artículos
            }

        # Agregar detalles del artículo a la lista correspondiente
        articulo = f"articulo{len(pedidos_dict[pedido_id]['Articulos']) + 1}"
        pedidos_dict[pedido_id]["Articulos"].append({
            articulo: row["Articulo "],
            "Color": row["Color"],
            "Modulos": row["Modulos"],
            "Pares": row["Pares"]
        })

    # Convertir el diccionario en una lista de diccionarios
    lista_pedidos = list(pedidos_dict.values())
    return lista_pedidos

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
