from DataBase.LocalDataBase import LocalDataBase as ld
from DataBase.firebase import firebase as fb
from DataBase.GoogleSheets import GoogleSheet as gs
import os
from dotenv import load_dotenv
import pandas as pd

# localData = pd.DataFrame()
# remoteData = pd.DataFrame()

def main():
    global  localData
    global remoteData
    while 1:
        print("\n"
            "Elija una opción:\n"
            "Obtener base de datos localmente: opción 1\n"
            "Obtener datos desde Google Sheets: opción 2\n"
            "Sincronizar en la nube de Firestore: opción 3\n"
            "Sincronizar la base de datos local con google sheets: opción 4\n"
            "Consolidar información de los clientes en csv: opción 5\n"
            "Salir : Opción 6\n"
        )
        option = input()

        if( option == '1'):
            print (os.environ['DATA_BASE_PATH'])
            localData = getLocalDb()
            print(localData)
        elif( option == '2'):
            print("Descargando datos ...\n")
            remoteData = getGoogleSheet()
        elif( option == '3'):
            if (not(remoteData.empty)):
                updateLocalDb()
                updateFirebase()
            else:
                print("No hay datos cargados previamente. Obtenga la base de datos de forma local o remota.\n")
        elif( option == '6'):
            print("Cerrando programa...\n")
            os._exit(0)
        else:
            print("Entrada no válida, elija otra opción\n")

def getLocalDb():
    data = ld(os.environ['DATA_BASE_PATH'])
    if(data.isEmpty()):
        return data
    else:
        return data.filterByNaN()
def updateFirebase():
    firestore = fb(os.environ['PATH_AUTH_FIREBASE'])
    print("Sincronizando datos de pedidos en firestore...\n")
    for i in range(len(remoteData.index)):
        data = ld.getDiccionaryFromRow(i, remoteData)
        print(data,'\n')
        firestore.addDocumentInCollection('Orders',data['N° '],data)
    print("Sincronización de pedidos finalizada.")

def getGoogleSheet():
    sheet = gs(os.environ['JSON_FILE'],os.environ['SHEET_DOCUMENT'],os.environ['SHEET_NAME'])
    return sheet.getDf()
    

def updateLocalDb ():
    print("Creando una copia local de los datos...\n")
    localData = remoteData
    localData.to_csv(os.environ['DATA_BASE_PATH'])


# def clientInformation():
    # print("Cargando información de clientes consolidada...\n")
    # nameClient, dataClient = localDb.clientInfoConsolidate()
    # for i in range(len(nameClient)):
    #     for j in range(0,len(dataClient[nameClient[i]])):
    #         print('\n',nameClient[i],'\n',dict(dataClient[nameClient[i]].iloc[j]))      
    #         remoteDb.addDocumentInCollection(nameClient[i],dataClient[nameClient[i]]['N° '][j],dataClient[nameClient[i]].iloc[j])


if __name__ == '__main__':   
    load_dotenv()                   
    main()