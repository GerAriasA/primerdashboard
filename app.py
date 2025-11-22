import dash
from dash import dcc, html, Input, Output
import pandas as pd
import plotly.express as px

# --- Cargar y preparar datos ---
df = pd.read_excel('Data/ventasdashboard.xlsx')
df['Order Date'] = pd.to_datetime(
    df['Order Date'], unit='D', origin='1899-12-30'
)

# --- Inicializar la app de Dash ---
app = dash.Dash(__name__)

# --- Estilos ---
STYLE = {
    'main_container': {'backgroundColor': '#f0f2f5', 'padding': '20px'},
    'title': {
        'textAlign': 'center', 'color': '#506784', 'marginBottom': '20px'
    },
    'date_picker_container': {
        'textAlign': 'center', 'marginBottom': '20px'
    },
    'kpi_container': {
        'display': 'flex',
        'justifyContent': 'space-around',
        'marginBottom': '20px'
    },
    'kpi_card': {
        'backgroundColor': 'white', 'padding': '20px',
        'borderRadius': '8px', 'width': '23%', 'textAlign': 'center',
        'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'
    },
    'graph_container': {
        'display': 'flex',
        'justifyContent': 'space-around',
        'marginBottom': '20px'
    },
    'main_graph_container': {
        'backgroundColor': 'white', 'padding': '10px',
        'borderRadius': '8px', 'marginBottom': '20px',
        'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'
    },
    'graph': {'width': '48%'}
}

# --- Diseño del dashboard ---
app.layout = html.Div(style=STYLE['main_container'], children=[
    html.H1('Overview Dashboard', style=STYLE['title']),

    html.Div(style=STYLE['date_picker_container'], children=[
        dcc.DatePickerSingle(
            id='start-date-picker',
            date=df['Order Date'].min(),
            display_format='YYYY-MM-DD'
        ),
        dcc.DatePickerSingle(
            id='end-date-picker',
            date=df['Order Date'].max(),
            display_format='YYYY-MM-DD'
        ),
    ]),

    html.Div(id='kpi-container', style=STYLE['kpi_container']),
    html.Div(id='main-graph-container', style=STYLE['main_graph_container']),
    html.Div(id='graphs-container-1', style=STYLE['graph_container']),
    html.Div(id='graphs-container-2', style=STYLE['graph_container']),
])


@app.callback(
    Output('kpi-container', 'children'),
    Output('main-graph-container', 'children'),
    Output('graphs-container-1', 'children'),
    Output('graphs-container-2', 'children'),
    Input('start-date-picker', 'date'),
    Input('end-date-picker', 'date')
)
def update_dashboard(start_date, end_date):
    dff = df[(df['Order Date'] >= start_date) & (df['Order Date'] <= end_date)]

    # KPIs
    kpis = [
        html.Div(style=STYLE['kpi_card'], children=[
            html.H3('SALES'), html.H2(f"${dff['Sales'].sum():,.2f}")
        ]),
        html.Div(style=STYLE['kpi_card'], children=[
            html.H3('PROFIT'), html.H2(f"${dff['Profit'].sum():,.2f}")
        ]),
        html.Div(style=STYLE['kpi_card'], children=[
            html.H3('# ORDERS'), html.H2(f"{dff['Order ID'].nunique():,}")
        ]),
        html.Div(style=STYLE['kpi_card'], children=[
            html.H3('# CUSTOMERS'),
            html.H2(f"{dff['Customer ID'].nunique():,}")
        ]),
    ]

    # Figuras
    sales_by_region = dff.groupby('Region')['Sales'].sum().reset_index()
    fig_region = px.bar(
        sales_by_region, x='Region', y='Sales', title='Sales | By Region'
    )

    sales_by_category = dff.groupby('Category')['Sales'].sum().reset_index()
    fig_category = px.bar(
        sales_by_category, x='Category', y='Sales',
        title='Sales | By Category'
    )

    sales_by_segment = dff.groupby('Segment')['Sales'].sum().reset_index()
    fig_segment = px.bar(
        sales_by_segment, x='Segment', y='Sales', title='Sales | By Segment'
    )

    subcat = dff.groupby('Sub-Category')['Sales'].sum().nlargest(10).reset_index()
    fig_subcategory = px.bar(
        subcat, y='Sub-Category', x='Sales',
        title='Sales | By Top 10 Sub-Category', orientation='h'
    )

    cust = dff.groupby('Customer Name')['Sales'].sum().nlargest(10).reset_index()
    fig_top_customers = px.bar(
        cust, y='Customer Name', x='Sales',
        title='Sales | By Top 10 Customers', orientation='h'
    )

    # Contenedores
    main_graph_container = dcc.Graph(figure=fig_region)
    graphs1 = [
        dcc.Graph(figure=fig_category, style=STYLE['graph']),
        dcc.Graph(figure=fig_segment, style=STYLE['graph']),
    ]
    graphs2 = [
        dcc.Graph(figure=fig_subcategory, style=STYLE['graph']),
        dcc.Graph(figure=fig_top_customers, style=STYLE['graph']),
    ]

    return kpis, main_graph_container, graphs1, graphs2


if __name__ == '__main__':
    app.run(debug=True)
