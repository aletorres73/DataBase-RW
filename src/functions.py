from DataBase.LocalDataBase import LocalDataBase as ld
from DataBase.GoogleSheets import GoogleSheet as gs
from DataBase.firebase import firebase as fb
import pandas as pd
from headers import Config

hs = Config()
firestore = fb(hs.path_auth_firebase)
dataBaseList = [hs.r_clients, hs.r_orders, hs.r_buy_orders, hs.r_payments]
nameSheets = [hs.clients, hs.orders, hs.buy_orders, hs.billing, hs.payments]
nameDb = [hs.test_old_clients, hs.test_old_buy_orders, hs.test_old_billing, hs.test_old_payments]

def init():
    db = {name: ld(name).filterByNaN() for name in nameDb}
    return db

def getDataGs():
    try:
        print('Descargando...\n')
        sheets = gs(hs.json_file, hs.document, sheet='allSheets').getAllSheets()
        return {nameSheets[i]: sheets[i] for i in range(len(nameSheets))}
    except Exception as e:
        print(f"In Google Sheet Error, getDataGs(): {e}")

def checkDbIsEmpty(sheetName=None, db=None) -> bool:
    if sheetName and db:
        return db.get(sheetName, pd.DataFrame()).empty
    return all(value.empty for value in db.values())

def saveLocalDb(db=None):
    try:
        for name in db.keys():
            if name == hs.clients:
                db[name].to_csv(hs.test_new_clients)
            elif name == hs.orders:
                db[name].to_csv(hs.test_new_orders)
            elif name == hs.buy_orders:
                db[name].to_csv(hs.test_new_buy_orders)
            elif name == hs.billing:
                db[name].to_csv(hs.test_new_billing)
            elif name == hs.payments:
                db[name].to_csv(hs.test_new_payments)
    except Exception as e:
        print(f"In saveLocalDb: {e}")

def updateLocalDb(sheetName, df):
    try:
        if sheetName == hs.clients:
            df.to_csv(hs.test_old_clients)
        elif sheetName == hs.orders:
            df.to_csv(hs.test_old_orders)
        elif sheetName == hs.buy_orders:
            df.to_csv(hs.test_old_buy_orders)
        elif sheetName == hs.billing:
            df.to_csv(hs.test_old_billing)
        elif sheetName == hs.payments:
            df.to_csv(hs.test_old_payments)
    except Exception as e:
        print(f"In updateLocalDb: {e}")

def updateFirebase(sheetName):
    def syncData(old_data, new_data, collection_name, group_func, id_field):
        to_update = ld.compareDataFrames(new_data, old_data)
        option = input("Sincronizar base de datos completa? y/n:\n")
        if len(to_update) and (option == "n") > 0:
            list_old = group_func(ld.getDictionaryListFromDf(old_data))
            list_new = group_func(to_update)
            joined_data = ld.joinList(list_old, list_new, id_field)
            for item in joined_data:
                id = item[id_field]
                print(f"{id_field}: {id}")
                print(item, '\n')
                firestore.addDocumentInCollection(collection_name, str(id), item)
            updateLocalDb(sheetName, new_data)
            print(f"Sincronización de {collection_name} finalizada.")
        elif(option == "y"):
            list_new = group_func(ld.getDictionaryListFromDf(new_data))
            for item in list_new:
                id = item[id_field]
                print(f"{id_field}: {id}")
                print(item, '\n')
                firestore.addDocumentInCollection(collection_name, str(id), item)
            updateLocalDb(sheetName, new_data)
            print(f"Sincronización de {collection_name} finalizada.")
        else:
            print(f"Sin datos en {collection_name} para actualizar.\n")

    if sheetName == hs.orders:
        syncData(ld(hs.test_old_orders).filterByNaN(), ld(hs.test_new_orders).filterByNaN(), 'Orders', lambda x: x, 'N° ')
    elif sheetName == hs.buy_orders:
        syncData(ld(hs.test_old_buy_orders).filterByNaN(), ld(hs.test_new_buy_orders).filterByNaN(), 'buyOrders', agrupar_por_pedido, 'Pedido Id')
    elif sheetName == hs.billing:
        syncData(ld(hs.test_old_billing).filterByNaN(), ld(hs.test_new_billing).filterByNaN(), 'billings', agrupar_por_facturacion, 'Numero')
    elif sheetName == hs.payments:
        syncData(ld(hs.test_old_payments).filterByNaN(),ld(hs.test_new_payments).filterByNaN(),'paymentRegister',agrupar_por_pagos,'Pago Id')
    elif sheetName == hs.clients:
        syncData(ld(hs.test_old_clients).filterByNaN(),ld(hs.test_new_clients).filterByNaN(),'clients',lambda x: x, 'Cliente Id')
    else:
        print("No hay datos para sincronizar.\n")

def agrupar_por_facturacion(data):
    return agrupar_por_campo(
        data,
        "Numero",
        ["Orden", "Fecha", "Marca", "Total", "Tipo Facturacion", "Fecha recepción", "Fecha Pago","Pagado", "Saldo", "Estado"],
        "Articulos",
        ["Articulo", "Color", "Pares", "Importe"]
    )

def agrupar_por_pedido(data):
    return agrupar_por_campo(data, "Pedido Id", ["Orden Id", "Fecha de carga", "Marca", "Plazo de entrega", "Comentarios", "Tipo", "Facturación"], "Articulos", ["Articulo", "Color", "Entregados", "Pares"])

def agrupar_por_pagos(data):
    grouped_dict = {}
    id_field = "Pago Id"
    
    for row in data:
        id_value = row[id_field]
        client_id = row.get("Cliente ID", "")
        if client_id:
            cliente_nombre = getFromDb(hs.clients, "Cliente Id", "Razon Social", client_id)
        else:
            cliente_nombre = row["Razón social"]

        if id_value not in grouped_dict:
            grouped_dict[id_value] = {
                "Client ID" : client_id.split('.')[0] ,
                "Fecha": row["Fecha"],
                "Marca": row["Marca"],
                "Pago Id": int(row["Pago Id"]),
                "Razón Social": cliente_nombre,
                "Remito": row["Remito"],
                "Tipo": row["Tipo"],
                "Monto pagado": float(row["Monto pagado"].split('$')[1].replace(",", ""))
            }
        else:
            grouped_dict[id_value]["Monto pagado"] += float(row["Monto pagado"].split('$')[1].replace(",", ""))
            
    return list(grouped_dict.values())

def agrupar_por_campo(data, id_field, fields, list_field, item_fields):
    grouped_dict = {}

    for row in data:
        id_value = row[id_field]
        cliente_nombre = getFromDb(hs.clients, "Cliente Id", "Razon Social", row["Cliente Id"])

        if id_value not in grouped_dict:
            grouped_dict[id_value] = {field: row[field] if not pd.isna(row[field]) else "" for field in fields}
            grouped_dict[id_value].update({
                id_field: str(row[id_field]).split('.')[0] if not pd.isna(row[id_field]) else "",
                "Razon Social": cliente_nombre,
                "Cliente id": row["Cliente Id"],
                list_field: []
            })

        grouped_dict[id_value][list_field].append({field: str(row[field]).split('.')[0] if not pd.isna(row[field]) else "" for field in item_fields})

    return list(grouped_dict.values())

def getFromDb(name, from_field, to_field, value):
    try:
        if name == hs.clients:
            db = ld(hs.test_new_clients).filterByNaN()
            return db[db[from_field] == int(float(value))][to_field]._values[0]
    except Exception as e:
        print("Error in getFromDb:", e)

def consolidateInfoClient(df):
    global nameClient, ordersClient
    nameClient, ordersClient = ld.clientInfoConsolidateForCsv(df)

def showInfoClient():
    optionList = {str(i): nameClient[i] for i in range(len(nameClient))}

    while True:
        for name, index in optionList.items():
            print(f"{name}: {index}")
        option = input("\nIngrese una opción o presione 'q' para salir.\n")

        if option == 'q':
            break
        elif option in optionList:
            print(f"La opción elegida es: {optionList[option]}\n  Ordenes de pedidos:\n{ordersClient[optionList[option]]}")
            print("Presione 'q' para volver al inicio o elija otro cliente para ver la información disponible.\n")
        else:
            print("Entrada no válida\n")
