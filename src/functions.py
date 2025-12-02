from DataBase.LocalDataBase import LocalDataBase as ld
from DataBase.GoogleSheets import GoogleSheet as gs
from DataBase.firebase import firebase as fb
import pandas as pd
from headers import Config
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
import datetime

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
    client_id = int(input("Ingrese Id de cliente: "))
    result_dict = ld.clientInfoConsolidateForCsv(dataFrame=df, client_id=client_id)
    
    if result_dict:
        # Mostrar en consola
        for key, value in result_dict.items():
            print(f"\n=== {key} ===")
            print(value)
        
        # Exportar a Excel
        filename = f"C:\\Users\\aleln\\OneDrive\\Escritorio\\reporte_cliente_{client_id}.xlsx"
        export = input("¿Eportar a PDF? (s/n): ")
        if export == 's':
            export_to_excel(result_dict, filename)
        else:
            return
    else:
        print("No se encontraron datos para este cliente.")

def export_to_excel(result_dict, filename="C:\\Users\\aleln\\OneDrive\\Escritorio\\reporte_cliente.xlsx"):
    """
    Exporta el diccionario de resultados a un archivo Excel formateado.
    """
    if not result_dict:
        print("No hay datos para exportar.")
        return
    
    # Crear libro y hoja
    wb = Workbook()
    ws = wb.active
    ws.title = "Reporte Cliente"
    
    # Estilos
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)
    align_center = Alignment(horizontal="center", vertical="center")
    align_right = Alignment(horizontal="right", vertical="center")
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    current_row = 1
    
    for marca, df_marca in result_dict.items():
        # Título de la marca (como en la imagen)
        ws.merge_cells(start_row=current_row, start_column=1, end_row=current_row, end_column=5)
        title_cell = ws.cell(row=current_row, column=1, value=marca.upper())
        title_cell.font = Font(bold=True, size=12)
        title_cell.alignment = align_center
        current_row += 1
        
        # Encabezados de la tabla
        headers = ["Numero", "Fecha", "Total", "Pagado", "Saldo"]
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=current_row, column=col_num, value=header)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = align_center
            cell.border = border
        
        current_row += 1
        
        # Datos de la tabla
        for _, row in df_marca.iterrows():
            # Asegurar formato de fecha
            fecha_val = row["Fecha"]
            if isinstance(fecha_val, str):
                # Intentar convertir si es string
                try:
                    fecha_val = datetime.datetime.strptime(fecha_val, "%d/%m/%Y")
                except:
                    pass
            
            # Escribir valores
            ws.cell(row=current_row, column=1, value=row["Numero"]).border = border
            ws.cell(row=current_row, column=2, value=fecha_val).border = border
            ws.cell(row=current_row, column=3, value=row["Total"]).border = border
            ws.cell(row=current_row, column=4, value=row["Pagado"]).border = border
            ws.cell(row=current_row, column=5, value=row["Saldo"]).border = border
            
            # Formato numérico para columnas 3-5
            for col in [3, 4, 5]:
                ws.cell(row=current_row, column=col).number_format = '"$"#,##0.00'
                ws.cell(row=current_row, column=col).alignment = align_right
            
            # Formato fecha
            ws.cell(row=current_row, column=2).number_format = "DD/MM/YYYY"
            ws.cell(row=current_row, column=2).alignment = align_center
            
            current_row += 1
        
        # Añadir fila vacía entre marcas
        current_row += 1
    
    # Ajustar anchos de columnas
    column_widths = [15, 12, 15, 15, 15]
    for i, width in enumerate(column_widths, 1):
        ws.column_dimensions[chr(64 + i)].width = width
    
    # Guardar archivo
    wb.save(filename)
    print(f"✅ Reporte guardado como: {filename}")
