from DataBase.LocalDataBase import LocalDataBase
from DataBase.firebase import firebase
from os import getenv
import os
from dotenv import load_dotenv

# PATH = os.environ['DATA_BASE_PATH']

def main():
    print (os.environ['DATA_BASE_PATH'])
    localDb = LocalDataBase(os.environ['DATA_BASE_PATH'])
    localDb.printData()
    remoteDb = firebase(os.environ['PATH_AUTH_FIREBASE'])

    localDb.filterByNaN()
    localDb.printData()
    size = localDb.getSize()

    # print("Sincronizando datos de pedidos en firestore...\n")
    # for i in range(size):
    #     data = localDb.getDiccionaryFromRow(i)
    #     print(data)
    #     remoteDb.addDocumentInCollection('Orders',data['N° '],data)
    # print("Sincronización de pedidos finalizada.")

    print("Cargando información de clientes consolidada...\n")
    nameClient, dataClient = localDb.clientInfoConsolidate()
    for i in range(len(nameClient)):
        for j in range(0,len(dataClient[nameClient[i]])):
            print('\n',nameClient[i],'\n',dict(dataClient[nameClient[i]].iloc[j]))      
            remoteDb.addDocumentInCollection(nameClient[i],dataClient[nameClient[i]]['N° '][j],dataClient[nameClient[i]].iloc[j])

if __name__ == '__main__':   
    load_dotenv()                   
    main()