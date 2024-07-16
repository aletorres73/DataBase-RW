from dotenv import load_dotenv
import functions as fun
import os

load_dotenv()   

ORDERS = os.environ.get('SHEET_ORDERS')
BUY_ORDERS = os.environ.get('SHEET_BUY_ORDERS')
BILLINGS= os.environ.get('SHEET_BILLING')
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
            fun.getDataGs()
            fun.saveLocalDb()
            fun.printDb(ORDERS)
        else:
            fun.printDb(ORDERS)

    elif option == '2':
        fun.getDataGs()
        if fun.checkDbIsEmpty():
            print("No hay datos provenientes de google sheets...\n")
        else:
            fun.saveLocalDb()
            print("Base de datos sincronizada con google sheets.\n")
        
    elif option == '3':
        option = input("\nIngrese 1 para sincronizar ordenes.\n" 
                    "Ingrese 2 para sincronizar pedidos.\n"
                    "Ingrese 3 para sincronizar la facturación.\n"
                    "Presione q para volver. \n")
        if option == '1':
            fun.updateFirebase(ORDERS)

        elif option == '2':
            fun.updateFirebase(BUY_ORDERS)
        
        elif option == '3':
            fun.updateFirebase(BILLINGS)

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