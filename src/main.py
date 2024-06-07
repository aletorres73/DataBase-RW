from DataBase.LocalDataBase import LocalDataBase as ld
from DataBase.firebase import firebase as fb
from DataBase.GoogleSheets import GoogleSheet as gs
import os
from dotenv import load_dotenv
import pandas as pd

def getLocalDb():
    print(DATA_BASE_PATH,"\n")
    data = ld(DATA_BASE_PATH)
    return data.filterByNaN()


def updateFirebase(firestore):
    print("Sincronizando datos de pedidos en firestore...\n")
    for i in range(len(localData.index)):
        data = ld.getDiccionaryFromRow(i, remoteData)
        print(data,'\n')
        # payState = data['Estado de cobranza']
        # if payState == 'Cobrado' or payState == 'Cerrado' or payState == 'Cancelado': 
        firestore.addDocumentInCollection('Orders',data['N° '],data)
    print("Sincronización de pedidos finalizada.")

def getGoogleSheet():
    sheet = gs(JSON_FILE, SHEET_DOCUMENT ,SHEET_NAME)
    return sheet.getDf()
    
def updateLocalDb ():
    global remoteData
    global localData
    print("Creando una copia local de los datos...\n")
    localData = remoteData
    remoteData.to_csv(os.environ['DATA_BASE_PATH'])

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

def getRemoteData() -> bool:
    global remoteData
    print("No hay base de datos local, descargando información de google sheets...\n")

    remoteData = getGoogleSheet()
    if remoteData.empty:
        print("No hay datos provenientes de google sheets...\n")
        return False
    else:
        updateLocalDb()
        print(localData)
        print("Base de datos local sincronizada con google sheets.\n")
        return True


load_dotenv()   

DATA_BASE_PATH = os.environ.get('DATA_BASE_PATH')
PATH_AUTH_FIREBASE = os.environ.get('PATH_AUTH_FIREBASE')
JSON_FILE = os.environ.get('JSON_FILE')
SHEET_DOCUMENT = os.environ.get('SHEET_DOCUMENT')
SHEET_NAME = os.environ.get('SHEET_NAME')

localData = pd.DataFrame()
remoteData = pd.DataFrame()
ordersClient = dict()
balanceClient = dict()
nameClient = list()                

print("\nInciando...\n")
localData = getLocalDb()
firestore = fb(PATH_AUTH_FIREBASE)

if(localData.empty):
    if(getRemoteData()):
        print("\nBase de datos local: Ordenes de pedidos\n \n",localData)

while 1:
    print("\n"
        "Elija una opción:\n"
        "Obtener base de datos localmente: opción 1\n"
        "Obtener datos desde Google Sheets: opción 2\n"
        "Sincronizar en la nube de Firestore: opción 3\n"
        "Ver información por cliente: opción 4\n"
        "Salir : Opción 5"
    )
    option = input()
    print('\n')
    if option == '1':
        if(localData.empty):
            print (os.environ['DATA_BASE_PATH'])
            localData = getLocalDb()
            consolidateInfoClient(localData)
            print(localData)
            if(not remoteData.empty):
                option =input("Guardar los datos del drive en forma local?: s/n\n")
                if option == 's':
                    updateLocalDb()
                    print(localData)
                elif option == 'n':
                    continue
        else:
            print(localData)

    elif option == '2':
        print("Descargando datos ...\n")
        remoteData = getGoogleSheet()
        if remoteData.empty:
            print("No hay datos provenientes de google sheets...\n")
        else:
            updateLocalDb()
            print(remoteData)
            print("Base de datos local sincronizada con google sheets.\n")
        
    elif option == '3':
        if remoteData.empty:
            print("Descargando datos ...\n")
            try:
                remoteData = getGoogleSheet()
                updateLocalDb()
                print("Base de datos local sincronizada con google sheets.\n")
                updateFirebase(firestore)
            except Exception as e:
                print("No hay datos provenientes de Google Sheets...\n", e)
        else:
            updateLocalDb()
            print("Base de datos local sincronizada con google sheets.\n")
            updateFirebase(firestore)

    elif option == '4':
        consolidateInfoClient(localData)
        print('\n')
        showInfoClient()    

    elif( option == '5'):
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