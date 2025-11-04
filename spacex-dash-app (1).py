# Import required libraries
import pandas as pd
import dash
from dash import html
from dash import dcc
from dash.dependencies import Input, Output
import plotly.express as px

# Read the data into pandas dataframe
spacex_df = pd.read_csv("spacex_launch_dash.csv")
max_payload = spacex_df['Payload Mass (kg)'].max()
min_payload = spacex_df['Payload Mass (kg)'].min()

# Prepare dropdown options list
launch_sites = spacex_df['Launch Site'].unique().tolist()
dropdown_options = [{'label': 'All Sites', 'value': 'ALL'}]
for site in launch_sites:
    dropdown_options.append({'label': site, 'value': site})

# Create a dash application
app = dash.Dash(__name__)

# Create an app layout
app.layout = html.Div(children=[
    html.H1('SpaceX Launch Records Dashboard',
            style={'textAlign': 'center', 'color': '#503D36',
                   'font-size': 40}),
                   
    # TASK 1: Add a dropdown list to enable Launch Site selection
    dcc.Dropdown(id='site-dropdown',
                 options=dropdown_options, 
                 value='ALL',
                 placeholder="Select a Launch Site here",
                 searchable=True
    ),
    html.Br(),

    # TASK 2: Add a pie chart container
    html.Div(dcc.Graph(id='success-pie-chart')),
    html.Br(),

    html.P("Payload range (Kg):"),
    
    # TASK 3: Add a slider to select payload range
    dcc.RangeSlider(id='payload-slider',
                    min=0, max=10000, step=1000,
                    marks={i: f'{i} Kg' for i in range(0, 10001, 1000)},
                    value=[min_payload, max_payload]
    ),

    # TASK 4: Add a scatter chart container
    html.Div(dcc.Graph(id='success-payload-scatter-chart')),
])

# ----------------------------------------------------------------------
# CALLBACK FUNCTIONS
# ----------------------------------------------------------------------

# TASK 2 Callback: Renders the Pie Chart based on selected site
@app.callback(Output(component_id='success-pie-chart', component_property='figure'),
              Input(component_id='site-dropdown', component_property='value'))
def get_pie_chart(entered_site):
    if entered_site == 'ALL':
        # If ALL sites selected: Plot total successes (class=1) by Launch Site
        fig = px.pie(spacex_df,
                     values='class', 
                     names='Launch Site',
                     title='Total Successful Launches By Site (ALL SITES)')
        return fig
    else:
        # If a specific site selected: Plot Success (1) vs. Failure (0) for that site
        filtered_df = spacex_df[spacex_df['Launch Site'] == entered_site]
        site_counts = filtered_df['class'].value_counts().reset_index()
        site_counts.columns = ['Outcome', 'Count']
        site_counts['Outcome'] = site_counts['Outcome'].map({1: 'Success', 0: 'Failure'})
        
        fig = px.pie(site_counts,
                     values='Count',
                     names='Outcome',
                     title=f'Launch Outcome Distribution for Site: {entered_site}')
        return fig

# TASK 4 Callback: Renders the Scatter Chart based on site and payload range
@app.callback(Output(component_id='success-payload-scatter-chart', component_property='figure'),
              [Input(component_id='site-dropdown', component_property='value'), 
               Input(component_id='payload-slider', component_property='value')])
def get_scatter_chart(entered_site, payload_range):
    # Filter by payload range first
    low, high = payload_range
    payload_filtered_df = spacex_df[
        (spacex_df['Payload Mass (kg)'] >= low) & 
        (spacex_df['Payload Mass (kg)'] <= high)
    ]

    if entered_site == 'ALL':
        # Plot scatter for ALL sites within the payload range
        fig = px.scatter(
            payload_filtered_df,
            x='Payload Mass (kg)',
            y='class',
            color='Booster Version Category',
            title=f'Correlation between Payload and Success for All Sites (Payload: {low}kg - {high}kg)'
        )
        return fig
    else:
        # Filter for a SPECIFIC site within the payload range and plot scatter
        site_and_payload_filtered_df = payload_filtered_df[
            payload_filtered_df['Launch Site'] == entered_site
        ]

        fig = px.scatter(
            site_and_payload_filtered_df,
            x='Payload Mass (kg)',
            y='class',
            color='Booster Version Category',
            title=f'Correlation between Payload and Success for Site {entered_site} (Payload: {low}kg - {high}kg)'
        )
        return fig


# Run the app (using the corrected 'app.run' command)
if __name__ == '__main__':
    app.run(debug=True)