import functions as fun
from headers import Config
from dotenv import load_dotenv
from os import _exit, system

# load_dotenv()   

db = dict()               
hd = Config()

print("\nIniciando...")
db = fun.init()

while True:
    option = input("Elija una opción.\n\n"
        "Ver ordenes de clientes: opción 1\n"
        "Obtener repositorio de Google Sheets: opción 2\n"
        "Sincronizar la base de datos en la nube de Firestore: opción 3\n"
        "Ver información por cliente: opción 4\n"
        "Ingrese 5 para ver reporte de comisiones (IBA)\n"

        "Salir : Opción q\n")

    if option == '1':
        if(fun.checkDbIsEmpty(hd.orders, db)):
            db = fun.getDataGs()
            fun.saveLocalDb(db)
            print(db[hd.orders],'\n')
        else:
            print(db[hd.orders],'\n')

    elif option == '2':
        db = fun.getDataGs()
        if fun.checkDbIsEmpty(db= db):
            print("No hay cambios provenientes de google sheets...")
        else:
            print("Creando una copia local de los datos...")
            fun.saveLocalDb(db)
            print("Base de datos local sincronizada con google sheets.")
        
    elif option == '3':
        system('cls')
        option = input("\nIngrese 1 para sincronizar ordenes.\n" 
                    "Ingrese 2 para sincronizar pedidos.\n"
                    "Ingrese 3 para sincronizar la facturación.\n"
                    "Ingrese 4 para sincronizar registro de pagos.\n"
                    "Ingrese 5 para sincronizar registro de clientes.\n"
                    "Ingrese 6 para funciones auxiliares de sincronización.\n"
                    "Presione q para volver.\n")
        if option == '1':
            print("Sincronizando datos de ordenes en firestore...")
            fun.updateFirebase(hd.orders)

        elif option == '2':
            print("Sincronizando datos de pedidos en firestore...")
            fun.updateFirebase(hd.buy_orders)
        
        elif option == '3':
            print("Sincronizando datos de facturación en firestore...\n")
            fun.updateFirebase(hd.billing)
        
        elif option == '4':
            print("Sincronizando datos de pagos en firestore...\n")
            fun.updateFirebase(hd.payments)

        elif option == '5':
            print("Sincronizando datos de clientes en firestore...\n")
            fun.updateFirebase(hd.clients)

        elif option == '6':
            print("Funciones auxiliares de sincronización...\n")
            system('cls')
            fun.syncAuxFunctions()

        elif option == 'q':
            continue
                
    elif option == '4':
        try:
            print(db[hd.billing])
            fun.consolidateInfoClient(db[hd.billing])
        except:
            print(db[hd.test_old_billing])
            fun.consolidateInfoClient(db.get(hd.test_old_billing))
    
    elif option == '5':
        try:
            fun.generar_reporte_consolidado_pagos(db[hd.payments])
        except:
            fun.generar_reporte_consolidado_pagos(db.get(hd.test_old_payments))

    elif( option == 'q'):
        print("Cerrando programa...\n")
        _exit(0)
        
    else:
        print("Entrada no válida, elija otra opción\n")