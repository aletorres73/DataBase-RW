from DataBase.LocalDataBase import LocalDataBase as ld
from DataBase.GoogleSheets import GoogleSheet as gs
import os
from dotenv import load_dotenv

def getLocalDb(dataBasePath):
    print(dataBasePath)
    data = ld(dataBasePath)
    return data.filterByNaN()

def importToFirebase(JSON_FILE,DOCUMENT,ORDERS, firestore):
    print("Descargando datos ...\n")
    try:
        data = getDataGs(JSON_FILE,DOCUMENT,sheetName= ORDERS)
        if data.empty:
            print("No hay datos provenientes de google sheets...\n")
        else:   
            updateLocalDb(data)
            print("Base de datos local sincronizada con google sheets.\n")
            updateFirebase(firestore, data)
            return data
    except Exception as e:
        print("No hay datos provenientes de Google Sheets...\n", e)

def updateFirebase(firestore , data):
    print("Sincronizando datos de pedidos en firestore...\n")
    for i in range(len(localData.index)):
        _data = ld.getDiccionaryFromRow(i, data)
        print(_data,'\n')
        # payState = data['Estado de cobranza']
        # if payState == 'Cobrado' or payState == 'Cerrado' or payState == 'Cancelado': 
        firestore.addDocumentInCollection('Orders', _data['N° '], _data)
    print("Sincronización de pedidos finalizada.")

def getDataGs(json,document,sheetName):
    sheet = gs(json, document, sheet = sheetName)
    return sheet.getDf(sheetName)
    
def updateLocalDb (data):
    # global remoteData
    global localData
    print("Creando una copia local de los datos...\n")
    localData = data
    data.to_csv(os.environ['DATA_BASE_PATH'])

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

