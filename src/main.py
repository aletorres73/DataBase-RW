from DataBase.LocalDataBase import LocalDataBase as ld
from DataBase.firebase import firebase as fb
from DataBase.GoogleSheets import GoogleSheet as gs
import os
from dotenv import load_dotenv
import pandas as pd

def getLocalDb():
    print(DATA_BASE_PATH,"\n")
    data = ld(DATA_BASE_PATH)
    if not data.isEmpty():
        return data.filterByNaN().drop(columns= 'Unnamed: 0')

def updateFirebase():
    firestore = fb(PATH_AUTH_FIREBASE)
    print("Sincronizando datos de pedidos en firestore...\n")
    for i in range(len(remoteData.index)):
        data = ld.getDiccionaryFromRow(i, remoteData)
        print(data,'\n')
        firestore.addDocumentInCollection('Orders',data['N° '],data)
    print("Sincronización de pedidos finalizada.")

def getGoogleSheet():
    sheet = gs(JSON_FILE, SHEET_DOCUMENT ,SHEET_NAME)
    return sheet.getDf()
    
def updateLocalDb ():
    print("Creando una copia local de los datos...\n")
    localData = remoteData
    localData.to_csv(os.environ['DATA_BASE_PATH'])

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
            print("la opción elegida es: ", optionList[option],"\n", ordersClient[optionList[option]])
            print("Presione 'q' para volver al inicio o elija otro cliente para ver la información disponible.\n")
        else:
            print("Entrada no válida\n")
        option = int(input("ingrese una opción : "))



DATA_BASE_PATH = os.environ['DATA_BASE_PATH']
PATH_AUTH_FIREBASE = os.environ['PATH_AUTH_FIREBASE']
JSON_FILE = os.environ['JSON_FILE']
SHEET_DOCUMENT = os.environ['SHEET_DOCUMENT']
SHEET_NAME = os.environ['SHEET_NAME']

localData = pd.DataFrame()
remoteData = pd.DataFrame()
ordersClient = dict()
balanceClient = dict()
nameClient = list()

load_dotenv()                   

print("\nInciando...\n")
localData = getLocalDb()
if (localData.empty):
    "No hay base de datos local, descargando desde Google Sheets...\n"
    remoteData = getGoogleSheet()
    if (remoteData.empty):
        print("No hay información disponible.\n")
    else:
        print(remoteData)
else:
    consolidateInfoClient(localData)
    print("\nBase de datos local:\n",localData)

while 1:
    print("\n"
        "Elija una opción:\n"
        "Obtener base de datos localmente: opción 1\n"
        "Obtener datos desde Google Sheets: opción 2\n"
        "Sincronizar en la nube de Firestore: opción 3\n"
        "Sincronizar la base de datos local con google sheets: opción 4\n"
        "Ver información por cliente: opción 5\n"
        "Salir : Opción 6\n"
    )
    option = input()

    if option == '1':
        print (os.environ['DATA_BASE_PATH'])
        localData = getLocalDb()
        consolidateInfoClient(localData)
        print(localData)
    elif option == '2':
        print("Descargando datos ...\n")
        remoteData = getGoogleSheet()
        print(remoteData)
    elif option == '3':
        if not remoteData.empty:
            updateLocalDb()
            updateFirebase()
        else:
            print("No hay datos cargados previamente. Obtenga la base de datos de forma local o remota.\n")
    elif option == '4':
        if remoteData.empty:
            print("No hay datos provenientes de google sheets, descargue primero una copia remota\n")
        else:
            updateLocalDb()
    elif option == '5':
        showInfoClient()    
    elif( option == '6'):
        print("Cerrando programa...\n")
        os._exit(0)
    else:
        print("Entrada no válida, elija otra opción\n")


                
        # for j in range(0,len(data)):
        #     print('\n',nameClient[i],'\n',dict(data.iloc[j]))
            # for key in dataClient[nameClient[i]]:
            #     client = pd.concat(data)
            # print(client, '\n')      
    #         remoteDb.addDocumentInCollection(nameClient[i],dataClient[nameClient[i]]['N° '][j],dataClient[nameClient[i]].iloc[j])