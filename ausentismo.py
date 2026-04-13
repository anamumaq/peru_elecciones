import pandas as pd
import numpy as np
import plotly.express as px

df_2021 = pd.read_csv("Resultados_Elecciones_Generales_2021.csv", sep=';', encoding='latin1', index_col=False)
df_2016 = pd.read_csv("Resultados_Elecciones_Generales_2016.csv", sep=';', encoding='latin1', index_col=False)
df_2011 = pd.read_csv("Resultados_Elecciones_Generales_2011.csv", sep=';', encoding='latin1', index_col=False)
df_2006 = pd.read_csv("Resultados_Elecciones_Generales_2006.csv", sep=';', encoding='latin1', index_col=False)

df_2021['FECHA'] = '2021'
df_2016['FECHA'] = '2016'
df_2011['FECHA'] = '2011'
df_2006['FECHA'] = '2006'

df = pd.concat([df_2021, df_2016, df_2011, df_2006], ignore_index=True) 
# RELLENAR NA POR 0
numeric_cols = ['N_ELEC_HABIL', 'N_CVAS']
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors='coerce')
df[numeric_cols] = df[numeric_cols].fillna(0)


df = (df
 .query('DEPARTAMENTO not in ["AFRICA","AMERICA","ASIA","EUROPA","OCEANIA"]')
 .query("DESCRIP_ESTADO_ACTA != 'MESA NO INSTALADA' and DESCRIP_ESTADO_ACTA != 'CONTABILIZADAS ANULADAS'")
 .query("DEPARTAMENTO == 'LIMA'")
 .groupby(['FECHA', 'DEPARTAMENTO'])
 .agg({
    'N_ELEC_HABIL': 'sum',
    'N_CVAS': 'sum'
    })
 .reset_index()
 .assign(
    prct_ausentismo=lambda x: 100 - ((x['N_CVAS'] / x['N_ELEC_HABIL']) * 100))
)


fig = px.line(df, 
              x='FECHA', 
              y='prct_ausentismo', 
              title='<b>Porcentaje de ausentismo en Lima Departamento</b>',
              markers=True, # Agrega los puntos en cada fecha
              hover_data={
                  #'FECHA': '|%d %b, %Y', # Formato de fecha en el tooltip
                  'prct_ausentismo': ':.2f', # Formato de decimales
                  'N_ELEC_HABIL': ':,', # Formato de miles
                  'N_CVAS': ':,'
              },
              labels={
                  'prct_ausentismo': '% Ausentismo',
                  'N_ELEC_HABIL': 'Electores Hábiles',
                  'N_CVAS': 'Total Votos'
              })


fig.update_traces(
    mode='lines+markers+text', # Fuerza la aparición de texto, línea y puntos
    #text=df['prct_ausentismo'].apply(lambda x: f'{x:.1f}%'), # El texto que se mostrará
    text=df['prct_ausentismo'].apply(lambda x: f'<b>{x:.1f}%</b>'),
    textposition='top center', # Posición sobre el punto
    textfont=dict(
        family="Arial Black",
        size=22,
        color="black"
    ),
    line=dict(width=4, color='#303565'), # Línea más gruesa y moderna
    marker=dict(size=12, line=dict(width=2, color='white'))
)

fig.update_layout(
    width=900, height=700, # Formato 16:9 para Twitter
    plot_bgcolor='white',
    title_font_size=28,
    # Ajuste de fuentes de ejes
    font=dict(size=18), # Tamaño base para todo el gráfico
    xaxis=dict(
        title='<b>FECHA DE ELECCIÓN</b>',
        title_font=dict(size=20), # Título del eje X
        tickfont=dict(size=16),  # Números del eje X
        showgrid=False,
        linecolor='black'
    ),
    yaxis=dict(
        title='<b>% AUSENTISMO</b>',
        title_font=dict(size=20), # Título del eje Y
        tickfont=dict(size=16),  # Números del eje Y
        gridcolor='#EEEEEE',
        #cliponaxis=False # Para que no se corte el texto de arriba
    ),
    hoverlabel=dict(
        bgcolor="white",
        font_size=18,          # Tamaño de letra grande para el tooltip
        font_family="Arial",
        font_color="black"
    ),
margin=dict(l=80, r=50, t=100, b=120), 
    
    annotations=[
        dict(
            x=1,
            y=-0.22, # 2. AJUSTAMOS LA POSICIÓN (más abajo del eje)
            xref='paper',
            yref='paper',
            text='<i>source: datosabiertos.gob.pe/</i>',
            showarrow=False,
            font=dict(
                size=14,
                color="gray"
            ),
            align='right'
        )
    ]
)

fig.show()


# # Configuración del gráfico
# fig = px.line(df, 
#               x='FECHA', 
#               y='prct_ausentismo', 
#               title='<b>AUSENTISMO EN LIMA</b>',
#               markers=True,
#               hover_data={'N_ELEC_HABIL': ':,', 'N_CVAS': ':,'})

# # 1. Etiquetas de datos y línea
# fig.update_traces(
#     mode='lines+markers+text',
#     text=df['prct_ausentismo'].apply(lambda x: f'<b>{x:.1f}%</b>'),
#     textposition='top center',
#     textfont=dict(size=18, color="black"), # Etiquetas de puntos más grandes
#     line=dict(width=5, color='#1A73E8'),
#     marker=dict(size=12, line=dict(width=2, color='white'))
# )

# # 2. MEJORA RADICAL DE EJES
# fig.update_layout(
#     width=1200, height=675, # Formato 16:9 para Twitter
#     plot_bgcolor='white',
#     title_font_size=28,
#     # Ajuste de fuentes de ejes
#     font=dict(size=16), # Tamaño base para todo el gráfico
#     xaxis=dict(
#         title='<b>FECHA DE ELECCIÓN</b>',
#         title_font=dict(size=20), # Título del eje X
#         tickfont=dict(size=16),  # Números del eje X
#         showgrid=False,
#         linecolor='black'
#     ),
#     yaxis=dict(
#         title='<b>% AUSENTISMO</b>',
#         title_font=dict(size=20), # Título del eje Y
#         tickfont=dict(size=16),  # Números del eje Y
#         gridcolor='#EEEEEE'
#         #cliponaxis=False # Para que no se corte el texto de arriba
#     ),
#     margin=dict(l=80, r=50, t=100, b=80)
# )

# # Guardar como HTML para GitHub
# fig.write_html("index.html")

# # Guardar como Imagen para Twitter (requiere pip install kaleido)
# fig.write_image("grafico_twitter.png", scale=3) 

# fig.show()