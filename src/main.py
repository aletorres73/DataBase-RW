import functions as fun
from DataBase.firebase import firebase as fb
import os
from dotenv import load_dotenv
import pandas as pd

load_dotenv()   

DATA_BASE_PATH = os.environ.get('DATA_BASE_PATH')
PATH_AUTH_FIREBASE = os.environ.get('PATH_AUTH_FIREBASE')
JSON_FILE = os.environ.get('JSON_FILE')
DOCUMENT = os.environ.get('DOCUMENT_NAME')
ORDERS = os.environ.get('SHEET_ORDERS')
BUY_ORDERS = os.environ.get('SHEET_BUY_ORDERS')

localData = pd.DataFrame()
remoteData = list()
ordersClient = dict()
balanceClient = dict()
nameClient = list()                

print("\nInciando...\n")
localData = fun.getLocalDb(DATA_BASE_PATH)
firestore = fb(PATH_AUTH_FIREBASE)

while True:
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
            orders = fun.getDataGs(JSON_FILE,DOCUMENT,ORDERS)
            fun.updateLocalDb(data)
            print(localData)
        else:
            print(localData)

    elif option == '2':
        print("Descargando datos ...\n")
        data = fun.getDataGs(JSON_FILE,DOCUMENT,ORDERS)
        if data.empty:
            print("No hay datos provenientes de google sheets...\n")
        else:
            if remoteData == []:
                remoteData.append(data)
            else:
                remoteData[0] = data
            fun.updateLocalDb(data)
            print(localData)
            print("Base de datos local sincronizada con google sheets.\n")
        
    elif option == '3':
        if remoteData != []:
            if not remoteData[0].empty:
                remoteData[0] = fun.importToFirebase(JSON_FILE,DOCUMENT,ORDERS,firestore)
        else:
            remoteData.append(fun.importToFirebase(JSON_FILE,DOCUMENT,ORDERS,firestore))

    elif option == '4':
        fun.consolidateInfoClient(localData)
        print('\n')
        fun.showInfoClient()    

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