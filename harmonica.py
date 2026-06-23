import dash
from dash import html, dcc, Input, Output
from engine import HarmonicaTheoryEngine
from dash.exceptions import PreventUpdate
theory_engine = HarmonicaTheoryEngine()

# Suppress callback exceptions allows us to assign callbacks to IDs
# that might take a fraction of a second to render in dynamic layouts
app = dash.Dash(__name__, suppress_callback_exceptions=True)

ROW_ORDER = ['blow_bend_whole', 'blow_bend_half', 'blow', 'draw', 'draw_bend_half', 'draw_bend_whole', 'draw_bend_1_5']
ROW_LABELS = {
    'blow_bend_whole': 'Whole step bend', 'blow_bend_half': '1/2 step bend',
    'blow': 'BLOW', 'draw': 'DRAW',
    'draw_bend_half': '1/2 step bend', 'draw_bend_whole': 'Whole step bend', 'draw_bend_1_5': '1.5 step bend'
}


def create_dropdown(id, label, options, default_val, width='120px'):
    # Check if options is a simple list of strings/numbers, or already a list of dicts
    if isinstance(options, list) and len(options) > 0 and not isinstance(options[0], dict):
        formatted_options = [{'label': opt, 'value': opt} for opt in options]
    else:
        formatted_options = options

    return html.Div([
        html.Label(label, style={'fontWeight': 'bold', 'display': 'block', 'marginBottom': '5px'}),
        dcc.Dropdown(
            id=id,
            options=formatted_options,
            value=default_val,
            clearable=False,
            style={'width': width}
        )
    ], style={'marginRight': '15px'})


app.layout = html.Div(
    style={'fontFamily': 'Arial, sans-serif', 'padding': '20px', 'maxWidth': '1300px', 'margin': 'auto'}, children=[
        html.H2("Diatonic Harmonica Theory Explorer", style={'textAlign': 'center', 'marginBottom': '30px'}),

        # --- TOP SECTION: Inputs & Calculator ---
        html.Div(style={'display': 'flex', 'justifyContent': 'space-between', 'borderBottom': '2px solid #eee',
                        'paddingBottom': '20px', 'marginBottom': '20px'}, children=[
            html.Div(style={'width': '45%', 'padding': '15px', 'backgroundColor': '#f8f9fa', 'borderRadius': '8px',
                            'border': '1px solid #ddd'}, children=[
                html.H4("Master Grid Controls", style={'marginTop': '0', 'color': '#333'}),
                html.Div(style={'display': 'flex'}, children=[
                    # All 12 standard Harmonica Keys
                    create_dropdown('master-harp-key', 'Harp Key:',
                                    ['G', 'Ab', 'A', 'Bb', 'B', 'C', 'Db', 'D', 'Eb', 'E', 'F', 'F#'], 'C'),
                    # All 12 Positions
                    create_dropdown('master-position', 'Playing Position:', [
                        {'label': '1st (Ionian / Major)', 'value': 1},
                        {'label': '2nd (Mixolydian / Blues)', 'value': 2},
                        {'label': '3rd (Dorian / Minor)', 'value': 3},
                        {'label': '4th (Aeolian / Nat. Minor)', 'value': 4},
                        {'label': '5th (Phrygian)', 'value': 5},
                        {'label': '6th (Locrian)', 'value': 6},
                        {'label': '7th (Chromatic)', 'value': 7},
                        {'label': '8th (Chromatic)', 'value': 8},
                        {'label': '9th (Chromatic)', 'value': 9},
                        {'label': '10th (Chromatic)', 'value': 10},
                        {'label': '11th (Chromatic)', 'value': 11},
                        {'label': '12th (Lydian)', 'value': 12}
                    ], 2, width='240px')
                ])
            ]),
            html.Div(style={'width': '45%', 'padding': '15px', 'backgroundColor': '#e3f2fd', 'borderRadius': '8px',
                            'border': '1px solid #90caf9'}, children=[
                html.H4("Jam Session Calculator", style={'marginTop': '0', 'color': '#1565c0'}),
                html.Div(style={'display': 'flex', 'alignItems': 'center'}, children=[
                    # All 12 Song Keys
                    create_dropdown('calc-song-key', 'Band calls key of:',
                                    ['G', 'Ab', 'A', 'Bb', 'B', 'C', 'Db', 'D', 'Eb', 'E', 'F', 'F#'], 'G',
                                    width='100px'),
                    # Kept to the most common targets, added 4th for Minor
                    create_dropdown('calc-vibe', 'Vibe / Style:', [
                        {'label': 'Blues / Rock (2nd)', 'value': 2},
                        {'label': 'Folk / Major (1st)', 'value': 1},
                        {'label': 'Minor / Moody (3rd)', 'value': 3},
                        {'label': 'Nat. Minor (4th)', 'value': 4}
                    ], 2, width='180px'),
                ]),
                html.Div(id='calc-output', style={
                    'marginTop': '15px', 'padding': '10px', 'backgroundColor': '#fff',
                    'borderRadius': '4px', 'fontWeight': 'bold', 'color': '#d32f2f', 'textAlign': 'center'
                })
            ])
        ]),

        # --- BOTTOM SECTION: Windows (Stacked) ---
        html.Div(style={
            'display': 'flex',
            'flexDirection': 'column',  # This stacks them top-to-bottom
            'alignItems': 'center',  # Centers the grids horizontally
            'gap': '50px',  # Adds vertical breathing room between the two maps
            'marginTop': '20px'
        }, children=[

            # TOP WINDOW: Lead & Solo Roadmap
            html.Div(style={'width': '100%', 'maxWidth': '900px'}, children=[
                html.H3("Lead & Solo Roadmap", style={'textAlign': 'center', 'color': '#555', 'marginBottom': '5px'}),
                html.Div(style={'display': 'flex', 'justifyContent': 'center', 'marginBottom': '15px'}, children=[
                    create_dropdown('lead-scale-overlay', 'Soloing Overlay:', [
                        {'label': 'Full Diatonic (All 7 Notes)', 'value': 'full'},
                        {'label': 'Pentatonic Skeleton (Safe 5 Notes)', 'value': 'penta'},
                        {'label': 'Blues Scale (Highlights Blue Notes)', 'value': 'blues'},
                        {'label': 'Core Arpeggio (Root, 3rd, 5th)', 'value': 'arpeggio'}
                    ], 'full', width='300px')
                ]),
                html.Div(id='lead-grid-container')
            ]),

            # BOTTOM WINDOW: Rhythm & Chugging
            html.Div(style={'width': '100%', 'maxWidth': '900px'}, children=[
                html.H3("Rhythm & Chugging", style={'textAlign': 'center', 'color': '#555', 'marginBottom': '5px'}),
                html.Div(style={'textAlign': 'center', 'marginBottom': '15px', 'height': '30px'}, children=[
                    html.Label("Active Chord: ", style={'fontWeight': 'bold'}),
                    dcc.Input(id='active-chord-input', type='text', value='G',
                              style={'width': '60px', 'textAlign': 'center', 'fontSize': '16px', 'fontWeight': 'bold'})
                ]),
                html.Div(id='rhythm-grid-container')
            ])
        ])
    ])  # <-- Make sure to keep the closing bracket for the main app layout Div!


def build_html_grid(grid_data, view_mode, overlay_mode='full'):
    grid_cells = [html.Div()]
    for i in range(1, 11):
        grid_cells.append(html.Div(str(i), style={'textAlign': 'center', 'fontWeight': 'bold', 'paddingBottom': '5px'}))

    for row_key in ROW_ORDER:
        is_main_row = row_key in ['blow', 'draw']
        grid_cells.append(html.Div(ROW_LABELS[row_key], style={
            'textAlign': 'right', 'paddingRight': '10px', 'alignSelf': 'center',
            'fontSize': '11px', 'fontWeight': 'bold' if is_main_row else 'normal'
        }))

        for hole_num in range(1, 11):
            cell_data = grid_data[row_key].get(hole_num)

            if cell_data is None:
                grid_cells.append(html.Div(style={'backgroundColor': 'transparent'}))
                continue

            if 'blow_bend' in row_key:
                base_bg = '#ffcdd2'
            elif 'draw_bend' in row_key:
                base_bg = '#b3e5fc'
            else:
                base_bg = '#fff9c4'

            bg_color, border, opacity, text_color = '#f5f5f5', '1px solid #ccc', 0.15, '#000'

            # --- RHYTHM LOGIC ---
            if view_mode == 'rhythm':
                if cell_data['is_chord_tone']:
                    bg_color, border, opacity = '#69f0ae', '2px solid #000', 1.0
                else:
                    opacity = 0.2

            # --- LEAD LOGIC ---
            elif view_mode == 'lead':
                if cell_data['is_root']:
                    bg_color, opacity, border = '#ffb300', 1.0, '2px solid #000'

                # Check Blue Notes FIRST (Because the b5 isn't in the diatonic scale,
                # we have to catch it before it gets greyed out by the in_scale check!)
                elif overlay_mode == 'blues' and cell_data['is_blue_note']:
                    bg_color, opacity, border, text_color = '#1976d2', 1.0, '2px solid #000', '#fff'

                elif cell_data['in_scale']:
                    bg_color, border = base_bg, '1px solid #333'

                    if overlay_mode == 'full':
                        opacity = 1.0
                    elif overlay_mode in ['penta', 'blues']:
                        opacity = 1.0 if cell_data['is_pentatonic'] else 0.4
                    elif overlay_mode == 'arpeggio':
                        opacity = 1.0 if cell_data['is_arpeggio'] else 0.15
                else:
                    opacity = 0.15  # Strictly out of scale

            grid_cells.append(html.Div(
                style={
                    'backgroundColor': bg_color, 'opacity': opacity, 'border': border, 'color': text_color,
                    'display': 'flex', 'flexDirection': 'column', 'alignItems': 'center', 'justifyContent': 'center',
                    'height': '50px', 'boxSizing': 'border-box', 'transition': 'all 0.3s ease'
                },
                children=[
                    html.Span(cell_data['note'], style={'fontWeight': 'bold', 'fontSize': '14px'}),
                    html.Span(cell_data['interval'], style={'fontSize': '10px'})
                ]
            ))

    return html.Div(style={
        'display': 'grid',
        'gridTemplateColumns': '90px repeat(10, minmax(25px, 1fr))',
        'gap': '2px', 'backgroundColor': '#fff', 'padding': '10px'
    }, children=grid_cells)

# ==========================================
# CALLBACKS
# ==========================================
@app.callback(
    Output('lead-grid-container', 'children'),
    [Input('master-harp-key', 'value'), Input('master-position', 'value'), Input('lead-scale-overlay', 'value')]
)
def update_lead_grid(harp_key, position, overlay_mode):
    if harp_key is None or position is None:
        raise PreventUpdate

    data = theory_engine.generate_grid_data(harp_key, position)
    return build_html_grid(data['grid'], view_mode='lead', overlay_mode=overlay_mode)


@app.callback(
    Output('calc-output', 'children'),
    [Input('calc-song-key', 'value'), Input('calc-vibe', 'value')]
)
def run_reverse_calculator(song_key, vibe_position):
    # Guard against initial load None values
    if song_key is None or vibe_position is None:
        raise PreventUpdate

    suggested_harp = theory_engine.get_harp_for_song(song_key, vibe_position)
    return f"👉 Grab a [ {suggested_harp} ] Harp and play in {vibe_position} Position"



@app.callback(
    Output('rhythm-grid-container', 'children'),
    [Input('master-harp-key', 'value'), Input('master-position', 'value'), Input('active-chord-input', 'value')]
)
def update_rhythm_grid(harp_key, position, active_chord):
    # Guard against initial load None values
    if harp_key is None or position is None:
        raise PreventUpdate

    data = theory_engine.generate_grid_data(harp_key, position, active_chord_str=active_chord)
    return build_html_grid(data['grid'], view_mode='rhythm')


if __name__ == '__main__':
    app.run(debug=True)