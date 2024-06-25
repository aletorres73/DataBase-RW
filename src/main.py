from functions import dbLocal
from dotenv import load_dotenv
import functions as fun
import os

load_dotenv()   

ORDERS = os.environ.get('SHEET_ORDERS')
BUY_ORDERS = os.environ.get('SHEET_BUY_ORDERS')
SHEET_CLIENTS = os.environ.get('SHEET_CLIENTS')

ordersClient = dict()
balanceClient = dict()
nameClient = list()                

print("\nIniciando...\n")
fun.init()

while True:
    option = input("\nElija una opción.\n\n"
        "Obtener ordenes de clientes: opción 1\n"
        "Obtener repositorio de Google Sheets: opción 2\n"
        "Sincronizar en la nube de Firestore: opción 3\n"
        "Ver información por cliente: opción 4\n"
        "Salir : Opción 5\n")

    if option == '1':
        if(fun.checkDbIsEmpty(ORDERS)):
            fun.getDataGs(ORDERS)
            fun.saveLocalDb()
            fun.printDb(ORDERS)
        else:
            fun.printDb(ORDERS)

    elif option == '2':
        fun.getDataGs('allSheets')
        if fun.checkDbIsEmpty():
            print("No hay datos provenientes de google sheets...\n")
        else:
            fun.saveLocalDb()
            print("Base de datos sincronizada con google sheets.\n")
        
    elif option == '3':
        option = input("\nIngrese 1 para sincronizar ordenes.\n" 
                    "Ingrese 2 para sincronizar pedidos.\n"
                    "Presione q para volver. \n")
        ###Seguir desde acá
        if option == '1':
            fun.getDataGs(ORDERS)
            if not dbLocal[1].empty:
                fun.importToFirebase(ORDERS,dbLocal[0])

        elif option == '2':
            fun.getDataGs(BUY_ORDERS)
            if not dbLocal[2].empty:
                fun.importToFirebase(BUY_ORDERS,dbLocal[1])

        elif option == 'q':
            continue
                
    elif option == '4':
        # fun.consolidateInfoClient(dbLocal)
        # print('\n')
        # fun.showInfoClient()
        print("Funionalidad en desarrollo...\n")    

    elif( option == '5'):
        print("Cerrando programa...\n")
        os._exit(0)
        
    else:
        print("Entrada no válida, elija otra opción\n")