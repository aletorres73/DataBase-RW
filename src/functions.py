from DataBase.LocalDataBase import LocalDataBase as ld
from DataBase.LocalDataBase import consolidatePaymentsByMarcaYFecha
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
        ["Orden", "Fecha", "Marca", "Total", "Tipo Facturacion", 
         "Fecha recepción", "Fecha Pago","Pagado", "Saldo", "Estado"],
        "Articulos",
        ["Articulo", "Color", "Pares", "Importe"],
        date_fields=["Fecha", "Fecha recepción", "Fecha Pago"]
    )

def agrupar_por_pedido(data):
    return agrupar_por_campo(data, "Pedido Id", ["Orden Id", "Fecha de carga", "Marca", "Plazo de entrega", "Comentarios", "Tipo", "Facturación"], "Articulos", ["Articulo", "Color", "Entregados", "Pares"])

def agrupar_por_pagos(data):
    grouped_dict = {}
    id_field = "Pago Id"
    
    for row in data:
        id_value = row[id_field].split('.')[0]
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
                "Pago Id": int(id_value),
                "Razón Social": cliente_nombre,
                "Remito": row["Remito"],
                "Tipo": row["Tipo"],
                "Monto pagado": float(row["Monto pagado"].split('$')[1].replace(",", ""))
            }
        else:
            grouped_dict[id_value]["Monto pagado"] += float(row["Monto pagado"].split('$')[1].replace(",", ""))
            
    return list(grouped_dict.values())

def agrupar_por_campo(data, id_field, fields, list_field, item_fields, date_fields=None):
    grouped_dict = {}
    date_fields = date_fields or []

    def format_value(field, value):
        if pd.isna(value):
            return ""
        
        if field in date_fields:
            try:
                fecha = pd.to_datetime(value, errors="coerce", dayfirst = True)
                if pd.isna(fecha):
                    return ""
                return fecha.strftime("%d/%m/%Y")
            except Exception:
                return ""
        
        # comportamiento original para otros campos
        return str(value).split('.')[0]

    for row in data:
        id_value = row[id_field]
        cliente_nombre = getFromDb(hs.clients, "Cliente Id", "Razon Social", row["Cliente Id"])

        if id_value not in grouped_dict:
            grouped_dict[id_value] = {
                field: format_value(field, row[field]) 
                for field in fields
            }

            grouped_dict[id_value].update({
                id_field: format_value(id_field, row[id_field]),
                "Razon Social": cliente_nombre,
                "Cliente id": row["Cliente Id"],
                list_field: []
            })

        grouped_dict[id_value][list_field].append({
            field: format_value(field, row[field])
            for field in item_fields
        })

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
            print(f"\n=== {key.upper()} ===")
            print(f"{'Numero':<10} {'Fecha':<12} {'Total':>15} {'Pagado':>15} {'Saldo':>15}")
            print("-" * 67)
            
            for _, row in value.iterrows():
                total_fmt = f"${row['Total']:,.2f}"
                pagado_fmt = f"${row['Pagado']:,.2f}"
                saldo_fmt = f"${row['Saldo']:,.2f}"
                
                # Formatear fecha
                fecha_str = str(row["Fecha"])
                if len(fecha_str) > 10:
                    fecha_str = fecha_str[:10]
                
                print(f"{row['Numero']:<10} {fecha_str:<12} {total_fmt:>15} {pagado_fmt:>15} {saldo_fmt:>15}")
            
            # Total en consola también
            saldo_total = value["Saldo"].sum()
            print("-" * 67)
            print(f"{'TOTAL SALDO:':>52} ${saldo_total:,.2f}")
        
        # Exportar a Excel
        filename = f"C:\\Users\\aleln\\OneDrive\\Escritorio\\reporte_cliente_{client_id}.xlsx"
        export = input("¿Exportar a pdf? s/n: ")
        if export == 's':
            export_to_excel(result_dict, filename)
        else:
            return
    else:
        print("No se encontraron datos para este cliente.")

def generar_reporte_consolidado_pagos(df):
    """
    Función principal que integra todo el proceso.
    """
    print("="*60)
    print("REPORTE CONSOLIDADO DE PAGOS POR MARCA Y FECHA")
    print("="*60)
    
    # 1. CARGAR DATOS (aquí cargarías tu DataFrame real)
    # df = pd.read_excel("tus_datos.xlsx")  # o pd.read_csv()    
    # 2. OBTENER PARÁMETROS DEL USUARIO
    print("\n📋 CONFIGURACIÓN DEL REPORTE")
    print("-"*40)
    
    # Mostrar marcas disponibles
    marcas_disponibles = df["Marca"].dropna().unique()
    print(f"\n📌 Marcas disponibles en los datos:")
    for i, marca in enumerate(marcas_disponibles, 1):
        print(f"  {i}. {marca}")
    
    # Pedir marca
    marca_input = input("\n🔹 Ingrese el nombre de la marca: ").strip()
    
    if marca_input not in marcas_disponibles:
        print(f"⚠️  La marca '{marca_input}' no se encuentra en los datos.")
        print(f"   Marcas disponibles: {', '.join(marcas_disponibles)}")
        return
    
    # Opcional: permitir cambiar el rango de días
    print(f"\n📅 Rango de días por defecto: 20-21 de cada mes")
    cambiar_rango = input("¿Desea cambiar el rango de días? (s/n): ").strip().lower()
    
    dia_inicio = 20
    dia_fin = 21
    
    if cambiar_rango == 's':
        try:
            dia_inicio = int(input("Día de inicio: ").strip())
            dia_fin = int(input("Día de fin: ").strip())
            
            if dia_inicio < 1 or dia_inicio > 31 or dia_fin < 1 or dia_fin > 31:
                print("⚠️  Los días deben estar entre 1 y 31. Usando valores por defecto.")
                dia_inicio, dia_fin = 20, 21
            elif dia_inicio > dia_fin:
                print("⚠️  El día de inicio no puede ser mayor al día de fin. Usando valores por defecto.")
                dia_inicio, dia_fin = 20, 21
        except:
            print("⚠️  Entrada inválida. Usando valores por defecto (20-21).")
    
    print(f"\n🔧 Filtros aplicados:")
    print(f"   • Marca: {marca_input}")
    print(f"   • Rango de días: {dia_inicio}-{dia_fin} de cada mes")
    
    # 3. PROCESAR DATOS
    print("\n" + "="*60)
    print("PROCESANDO DATOS...")
    print("="*60)
    
    try:
        resultado = consolidatePaymentsByMarcaYFecha(
            df, 
            marca=marca_input,
            dia_inicio=dia_inicio,
            dia_fin=dia_fin
        )
        
        if not resultado:
            print("❌ No se generó ningún resultado.")
            return
        
        # 4. MOSTRAR RESUMEN
        print("\n" + "="*60)
        print("RESUMEN DEL REPORTE")
        print("="*60)
        
        for marca, segmentos in resultado.items():
            print(f"\n📊 MARCA: {marca}")
            print(f"   Rango de días: {dia_inicio}-{dia_fin} de cada mes")
            
            total_marca = 0
            total_registros = 0
            
            for segmento, tipos in segmentos.items():
                print(f"\n   📁 SEGMENTO: {segmento}")
                total_segmento = 0
                
                for tipo, df_tipo in tipos.items():
                    monto_tipo = df_tipo["Monto pagado"].sum() if not df_tipo.empty else 0
                    registros_tipo = len(df_tipo)
                    total_segmento += monto_tipo
                    total_registros += registros_tipo
                    
                    print(f"      🔸 {tipo}: {registros_tipo} registros - ${monto_tipo:,.2f}")
                
                total_marca += total_segmento
                print(f"      💰 Total segmento: ${total_segmento:,.2f}")
            
            print(f"\n   📈 RESUMEN FINAL:")
            print(f"      • Total registros: {total_registros}")
            print(f"      • Total monto: ${total_marca:,.2f}")
        
        # 5. EXPORTAR A EXCEL
        print("\n" + "="*60)
        exportar = input("¿Exportar a Excel? (s/n): ").strip().lower()
        
        if exportar == 's':
            filename = export_consolidated_payments_to_excel(resultado)
            print(f"\n✅ Reporte generado exitosamente: {filename}")
        else:
            print("\nℹ️  Reporte no exportado.")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

def export_to_excel(result_dict, filename="reporte_cliente.xlsx"):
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
    total_fill = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")
    total_font = Font(bold=True)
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
        
        # Convertir columnas numéricas a float y limpiar fechas
        df_marca["Total"] = pd.to_numeric(df_marca["Total"], errors='coerce').fillna(0)
        df_marca["Pagado"] = pd.to_numeric(df_marca["Pagado"], errors='coerce').fillna(0)
        df_marca["Saldo"] = pd.to_numeric(df_marca["Saldo"], errors='coerce').fillna(0)
        
        # Procesar cada fila
        saldo_total = 0
        
        for idx, row in df_marca.iterrows():
            # Procesar fecha - manejar diferentes formatos
            fecha_val = row["Fecha"]
            fecha_cell = None
            
            if isinstance(fecha_val, (datetime.date, datetime.datetime)):
                fecha_cell = fecha_val
            elif isinstance(fecha_val, str):
                # Intentar diferentes formatos de fecha
                for fmt in ["%d/%m/%Y", "%Y-%m-%d", "%m/%d/%Y", "%d-%m-%Y", "%Y/%m/%d"]:
                    try:
                        fecha_cell = datetime.datetime.strptime(fecha_val, fmt)
                        break
                    except (ValueError, TypeError):
                        continue
                if fecha_cell is None:
                    # Si no se puede parsear, dejar como string
                    fecha_cell = str(fecha_val)
            elif pd.isna(fecha_val):
                fecha_cell = ""
            else:
                fecha_cell = str(fecha_val)
            
            # Escribir valores
            ws.cell(row=current_row, column=1, value=row["Numero"]).border = border
            
            fecha_cell_obj = ws.cell(row=current_row, column=2, value=fecha_cell)
            fecha_cell_obj.border = border
            if isinstance(fecha_cell, (datetime.date, datetime.datetime)):
                fecha_cell_obj.number_format = "DD/MM/YYYY"
                fecha_cell_obj.alignment = align_center
            else:
                fecha_cell_obj.alignment = align_center
            
            # Valores numéricos
            total_val = float(row["Total"]) if pd.notna(row["Total"]) else 0
            pagado_val = float(row["Pagado"]) if pd.notna(row["Pagado"]) else 0
            saldo_val = float(row["Saldo"]) if pd.notna(row["Saldo"]) else 0
            
            ws.cell(row=current_row, column=3, value=total_val).border = border
            ws.cell(row=current_row, column=4, value=pagado_val).border = border
            ws.cell(row=current_row, column=5, value=saldo_val).border = border
            
            # Formato numérico para columnas 3-5
            for col in [3, 4, 5]:
                cell = ws.cell(row=current_row, column=col)
                cell.number_format = '"$"#,##0.00'
                cell.alignment = align_right
            
            # Acumular saldo total
            saldo_total += saldo_val
            
            current_row += 1
        
        # FILA DE TOTALES
        ws.merge_cells(start_row=current_row, start_column=1, end_row=current_row, end_column=4)
        total_label = ws.cell(row=current_row, column=1, value="TOTAL SALDO")
        total_label.fill = total_fill
        total_label.font = total_font
        total_label.alignment = Alignment(horizontal="right", vertical="center")
        total_label.border = border
        
        for col in range(1, 5):
            ws.cell(row=current_row, column=col).border = border
        
        # Celda de total
        total_cell = ws.cell(row=current_row, column=5, value=saldo_total)
        total_cell.fill = total_fill
        total_cell.font = total_font
        total_cell.number_format = '"$"#,##0.00'
        total_cell.alignment = align_right
        total_cell.border = border
        
        current_row += 2  # Dos filas vacías entre marcas
    
    # Ajustar anchos de columnas
    column_widths = [15, 12, 15, 15, 15]
    for i, width in enumerate(column_widths, 1):
        ws.column_dimensions[chr(64 + i)].width = width
    
    # Guardar archivo
    wb.save(filename)
    print(f"✅ Reporte guardado como: {filename}")

def export_consolidated_payments_to_excel(result_dict, filename=None):
    """
    Exporta el diccionario consolidado a un archivo Excel formateado.
    
    Args:
        result_dict: Diccionario con estructura Marca→Segmento→Tipo→DataFrame
        filename: Nombre del archivo (se genera automáticamente si es None)
    """
    if not result_dict:
        print("No hay datos para exportar.")
        return
    
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, Border, Side, PatternFill, numbers
    from openpyxl.utils import get_column_letter
    import time
    
    # Crear libro de trabajo
    wb = Workbook()
    
    # Eliminar hoja por defecto
    if "Sheet" in wb.sheetnames:
        std = wb["Sheet"]
        wb.remove(std)
    
    # Estilos
    estilo_titulo_marca = Font(bold=True, size=14, color="366092")
    estilo_subtitulo_segmento = Font(bold=True, size=12, italic=True, color="808080")
    estilo_subtitulo_tipo = Font(bold=True, size=11, color="000000")
    
    estilo_encabezado = Font(bold=True, color="FFFFFF")
    fill_encabezado = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    align_centro = Alignment(horizontal="center", vertical="center")
    align_derecha = Alignment(horizontal="right", vertical="center")
    
    borde = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # Para cada marca en el diccionario
    for marca, segmentos_dict in result_dict.items():
        # Crear nombre de hoja
        nombre_hoja = str(marca)[:31]
        for char in [":", "\\", "/", "?", "*", "[", "]"]:
            nombre_hoja = nombre_hoja.replace(char, "")
        
        ws = wb.create_sheet(title=nombre_hoja)
        fila_actual = 1
        
        # Título principal
        ws.merge_cells(start_row=fila_actual, start_column=1, end_row=fila_actual, end_column=7)
        ws.cell(row=fila_actual, column=1, 
                value=f"REPORTE CONSOLIDADO - MARCA: {marca.upper()}").font = Font(bold=True, size=16)
        ws.cell(row=fila_actual, column=1).alignment = align_centro
        fila_actual += 1
        
        ws.merge_cells(start_row=fila_actual, start_column=1, end_row=fila_actual, end_column=7)
        ws.cell(row=fila_actual, column=1, 
                value="(Filtrado: días 20-21 de cada mes)").font = Font(italic=True, size=10)
        ws.cell(row=fila_actual, column=1).alignment = align_centro
        fila_actual += 2
        
        # Variables para totales
        total_general_marca = 0
        
        # Para cada segmento en la marca
        for segmento, tipos_dict in segmentos_dict.items():
            # Subtítulo del segmento
            ws.merge_cells(start_row=fila_actual, start_column=1, end_row=fila_actual, end_column=7)
            ws.cell(row=fila_actual, column=1, value=f"SEGMENTO: {segmento}").font = estilo_subtitulo_segmento
            fila_actual += 1
            
            total_segmento = 0
            
            # Para cada tipo en el segmento
            for tipo, df_tipo in tipos_dict.items():
                # Subtítulo del tipo
                ws.merge_cells(start_row=fila_actual, start_column=1, end_row=fila_actual, end_column=7)
                ws.cell(row=fila_actual, column=1, value=f"TIPO: {tipo}").font = estilo_subtitulo_tipo
                fila_actual += 1
                
                if df_tipo.empty:
                    ws.cell(row=fila_actual, column=1, value="No hay datos")
                    fila_actual += 2
                    continue
                
                # Encabezados de la tabla
                encabezados = ["Fecha", "Razón social", "Remito", "Tipo", "Monto pagado", "Adcom"]
                
                for col_num, encabezado in enumerate(encabezados, 1):
                    celda = ws.cell(row=fila_actual, column=col_num, value=encabezado)
                    celda.font = estilo_encabezado
                    celda.fill = fill_encabezado
                    celda.alignment = align_centro
                    celda.border = borde
                
                fila_actual += 1
                
                # Datos de la tabla
                total_tipo = 0
                
                for idx, fila in df_tipo.iterrows():
                    # Formatear fecha
                    fecha_val = fila["Fecha"]
                    if isinstance(fecha_val, str):
                        try:
                            fecha_val = datetime.strptime(fecha_val, "%d/%m/%Y")
                        except:
                            pass
                    
                    ws.cell(row=fila_actual, column=1, value=fecha_val).border = borde
                    if isinstance(fecha_val, (datetime, pd.Timestamp)):
                        ws.cell(row=fila_actual, column=1).number_format = "DD/MM/YYYY"
                    
                    ws.cell(row=fila_actual, column=2, value=fila["Razón social"]).border = borde
                    ws.cell(row=fila_actual, column=3, value=fila["Remito"]).border = borde
                    ws.cell(row=fila_actual, column=4, value=fila["Tipo"]).border = borde
                    
                    monto = float(fila["Monto pagado"]) if pd.notna(fila["Monto pagado"]) else 0
                    celda_monto = ws.cell(row=fila_actual, column=5, value=monto)
                    celda_monto.number_format = '"$"#,##0.00'
                    celda_monto.alignment = align_derecha
                    celda_monto.border = borde
                    
                    ws.cell(row=fila_actual, column=6, value=fila["Adcom"]).border = borde
                    
                    total_tipo += monto
                    fila_actual += 1
                
                # Total por tipo
                ws.merge_cells(start_row=fila_actual, start_column=1, end_row=fila_actual, end_column=4)
                celda_total = ws.cell(row=fila_actual, column=1, value=f"Total {tipo}:")
                celda_total.font = Font(bold=True)
                celda_total.alignment = Alignment(horizontal="right")
                celda_total.border = borde
                
                for col in range(1, 5):
                    ws.cell(row=fila_actual, column=col).border = borde
                
                celda_monto_total = ws.cell(row=fila_actual, column=5, value=total_tipo)
                celda_monto_total.font = Font(bold=True)
                celda_monto_total.number_format = '"$"#,##0.00'
                celda_monto_total.alignment = align_derecha
                celda_monto_total.border = borde
                
                ws.cell(row=fila_actual, column=6, value="").border = borde
                
                total_segmento += total_tipo
                fila_actual += 2
            
            # Total por segmento
            ws.merge_cells(start_row=fila_actual, start_column=1, end_row=fila_actual, end_column=4)
            celda_total_seg = ws.cell(row=fila_actual, column=1, value=f"Total Segmento {segmento}:")
            celda_total_seg.font = Font(bold=True, color="366092")
            celda_total_seg.alignment = Alignment(horizontal="right")
            
            for col in range(1, 5):
                ws.cell(row=fila_actual, column=col).border = borde
            
            celda_monto_seg = ws.cell(row=fila_actual, column=5, value=total_segmento)
            celda_monto_seg.font = Font(bold=True, color="366092")
            celda_monto_seg.number_format = '"$"#,##0.00'
            celda_monto_seg.alignment = align_derecha
            celda_monto_seg.border = borde
            
            ws.cell(row=fila_actual, column=6, value="").border = borde
            
            total_general_marca += total_segmento
            fila_actual += 2
        
        # Total general de la marca
        ws.merge_cells(start_row=fila_actual, start_column=1, end_row=fila_actual, end_column=4)
        celda_total_marca = ws.cell(row=fila_actual, column=1, value=f"TOTAL MARCA {marca.upper()}:")
        celda_total_marca.font = Font(bold=True, size=12, color="FF0000")
        celda_total_marca.alignment = Alignment(horizontal="right")
        
        for col in range(1, 5):
            ws.cell(row=fila_actual, column=col).border = Border(
                top=Side(style='double'),
                bottom=Side(style='double')
            )
        
        celda_monto_marca = ws.cell(row=fila_actual, column=5, value=total_general_marca)
        celda_monto_marca.font = Font(bold=True, size=12, color="FF0000")
        celda_monto_marca.number_format = '"$"#,##0.00'
        celda_monto_marca.alignment = align_derecha
        celda_monto_marca.border = Border(
            top=Side(style='double'),
            bottom=Side(style='double')
        )
        
        ws.cell(row=fila_actual, column=6, value="").border = Border(
            top=Side(style='double'),
            bottom=Side(style='double')
        )
        
        # Ajustar anchos de columnas
        anchos = [12, 25, 12, 12, 15, 15]
        for i, ancho in enumerate(anchos, 1):
            ws.column_dimensions[get_column_letter(i)].width = ancho
    
    # Generar nombre de archivo si no se proporcionó
    if filename is None:
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        primera_marca = list(result_dict.keys())[0] if result_dict else "reporte"
        filename = f"C:\\Users\\aleln\\OneDrive\\Escritorio\\consolidado_{primera_marca}_{timestamp}.xlsx"
    
    # Guardar archivo
    wb.save(filename)
    print(f"✅ Reporte exportado como: {filename}")
    return filename

def syncAuxFunctions():
    print("Sincronización de timestamp en billings..\n")
    result = input("continuar? S/n: ")

    if result.lower() != 's':
        return

    try:
        billings = firestore.getAllDocumentsInCollection('billings')

        for billing in billings.values():
            timestamp_actual = billing.get("Timestamp")

            # si ya existe y es un número válido, no tocar
            if isinstance(timestamp_actual, (int, float)) and timestamp_actual > 0:
                continue

            numero = billing.get("Numero")
            fecha = billing.get("Fecha")

            if not numero or not fecha:
                print("Billing inválido, se omite:", billing)
                continue

            print(f"Actualizando billing Numero: {numero} con Fecha: {fecha}")

            timestamp = getTimestampFromDateString(fecha)

            if not isinstance(timestamp, (int, float)):
                print(f"Timestamp inválido para Numero {numero}: {timestamp}")
                continue

            print(f"Timestamp obtenido: {timestamp}")

            # actualización parcial, no overwrite total
            firestore.updateDocumentInCollection(
                'billings',
                str(numero),
                {"Timestamp": timestamp}
            )

        print("Sincronización finalizada.\n")

    except Exception as e:
        print(f"Error en syncAuxFunctions: {e}")


def getTimestampFromDateString(date_str):
    formats = [
        "%d/%m/%Y",
        "%Y-%m-%d",
        "%m/%d/%Y",
        "%d-%m-%Y",
        "%Y/%m/%d"
    ]   

    for fmt in formats:
        try:
            dt = datetime.datetime.strptime(date_str, fmt)
            dt = dt.replace(tzinfo=datetime.timezone.utc)
            return int(dt.timestamp() * 1000)
        except ValueError:
            pass

    print(f"No se pudo parsear la fecha: {date_str}")
    return None
