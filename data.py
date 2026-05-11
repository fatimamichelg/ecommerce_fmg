import pandas as pd

path = 'dataset_ecommerce_clean.xlsx'

detalle = pd.read_excel(path, sheet_name='DetallePedidos')
productos = pd.read_excel(path, sheet_name='Productos')
pedidos = pd.read_excel(path, sheet_name='Pedidos')
reviews = pd.read_excel(path, sheet_name='Reviews')
devoluciones = pd.read_excel(path, sheet_name='Devoluciones')
funnel = pd.read_excel(path, sheet_name='FunnelCompra')

# --- CHART 1: Ventas netas por categoria ---
detalle['VentaNeta'] = detalle['NumUnidades'] * detalle['PrecioUnitarioVenta'] * (1 - detalle['DescuentoLineaPct'])
detalle_prod = detalle.merge(productos[['ProductID','Categoria']], on='ProductID')
chart1 = detalle_prod.groupby('Categoria')['VentaNeta'].sum().round(0).astype(int).sort_values(ascending=False)
print("=== CHART 1: Ventas netas por categoria ===")
print(chart1)

# --- CHART 2: Devoluciones por categoria ---
dev_prod = devoluciones.merge(productos[['ProductID','Categoria']], on='ProductID')
chart2 = dev_prod.groupby('Categoria').size().sort_values(ascending=False)
print("\n=== CHART 2: Devoluciones por categoria ===")
print(chart2)

# --- CHART 3: Productos con peor rating ---
chart3 = reviews.groupby('ProductID')['Rating'].mean().reset_index()
chart3 = chart3.merge(productos[['ProductID','NombreProducto']], on='ProductID')
chart3 = chart3.sort_values('Rating').head(5)
chart3['Rating'] = chart3['Rating'].round(2)
print("\n=== CHART 3: Productos con peor rating ===")
print(chart3[['NombreProducto','Rating']].to_string())

# --- CHART 4: Tiempo entrega promedio por mes ---
pedidos['FechaPedido'] = pd.to_datetime(pedidos['FechaPedido'])
pedidos['Mes'] = pedidos['FechaPedido'].dt.strftime('%b')
pedidos['MesNum'] = pedidos['FechaPedido'].dt.month
pedidos_clean = pedidos[pedidos['TiempoEntregaDias'] <= 30]
chart4 = pedidos_clean.groupby(['MesNum','Mes'])['TiempoEntregaDias'].mean().round(2).reset_index()
chart4 = chart4.sort_values('MesNum')
print("\n=== CHART 4: Tiempo entrega promedio por mes ===")
print(chart4[['Mes','TiempoEntregaDias']].to_string())

# CHART 5: Tasa conversion por canal
chart5 = funnel.groupby('Canal')['TasaConversion'].mean().round(4)

# CHART 6: Estados de pedidos
chart6 = pedidos.groupby('EstadoPedido').size()
chart6_pct = (chart6 / chart6.sum() * 100).round(2)

# CHART 7: Tiempo entrega por provincia (map)
pedidos_clean = pedidos[pedidos['TiempoEntregaDias'] <= 30]
chart7 = pedidos_clean.groupby('ProvinciaEntrega')['TiempoEntregaDias'].mean().round(2)

# --- KPIs ---
total_pedidos = len(pedidos)
detalle['Beneficio'] = detalle['VentaNeta'] - (detalle['NumUnidades'] * detalle['PrecioCoste'])
ventas_netas = round(detalle['VentaNeta'].sum(), 0)
beneficio_neto = round(detalle['Beneficio'].sum(), 0)
rating_promedio = round(reviews['Rating'].mean(), 2)

import json

output = {
    'chart1': {'labels': list(chart1.index), 'values': [int(v) for v in chart1.values]},
    'chart2': {'labels': list(chart2.index), 'values': [int(v) for v in chart2.values]},
    'chart3': {'labels': list(chart3['NombreProducto']), 'values': [float(v) for v in chart3['Rating']]},
    'chart4': {'labels': list(chart4['Mes']), 'values': [float(v) for v in chart4['TiempoEntregaDias']]},
    'chart5': {'labels': list(chart5.index), 'values': [float(v) for v in chart5.values]},
    'chart6': {'labels': list(chart6_pct.index), 'values': [float(v) for v in chart6_pct.values]},
    'chart7': {'labels': list(chart7.index), 'values': [float(v) for v in chart7.values]},
    'kpis': {
    'total_pedidos': int(total_pedidos),
    'ventas_netas': int(ventas_netas),
    'beneficio_neto': int(beneficio_neto),
    'rating_promedio': float(rating_promedio)
}
}

with open('charts_data.json', 'w', encoding='utf-8') as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print("charts_data.json created!")