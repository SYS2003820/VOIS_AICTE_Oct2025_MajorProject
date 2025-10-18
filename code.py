import pandas as pd
import plotly.express as px

# --- STEP 1: Load Data ---
df = pd.read_csv("C:\\Users\\Lenovo\\Downloads\\Netflix Dataset.csv")

# --- STEP 2: Data Cleaning ---
df.drop_duplicates(inplace=True)

# Convert Release_Date to datetime
if 'Release_Date' in df.columns:
    df['Release_Date'] = pd.to_datetime(df['Release_Date'], errors='coerce')
    df['year_added'] = df['Release_Date'].dt.year
else:
    df['year_added'] = None

# Fill missing key columns
for col in ['Country', 'Category', 'Type']:
    if col in df.columns:
        df[col] = df[col].fillna('Unknown').astype(str)

# Strip whitespace
text_cols = df.select_dtypes(include='object').columns
df[text_cols] = df[text_cols].apply(lambda x: x.str.strip())

# --- STEP 3: Movies vs TV Shows Over the Years ---
if 'year_added' in df.columns and 'Category' in df.columns:
    df_year_cat = df.dropna(subset=['year_added'])
    df_year_cat['year_added'] = df_year_cat['year_added'].astype(int)
    
    fig1 = px.histogram(
        df_year_cat,
        x='year_added',
        color='Category',
        nbins=30,
        color_discrete_sequence=px.colors.qualitative.Vivid,
        title='Movies vs TV Shows Added Per Year'
    )
    fig1.update_layout(template='plotly_dark',
                       xaxis_title='Year',
                       yaxis_title='Number of Titles')
    fig1.show()

# --- STEP 4: Genre Popularity & Trend ---
if 'Type' in df.columns:
    df_genre = df.copy()
    df_genre['Type'] = df_genre['Type'].astype(str)
    df_genre = df_genre.assign(Type=df_genre['Type'].str.split(', '))
    df_genre = df_genre.explode('Type')

    # Top 10 genres overall
    top_genres = df_genre['Type'].value_counts().head(10).index.tolist()
    df_genre_trend = df_genre[df_genre['Type'].isin(top_genres)]
    
    if 'year_added' in df_genre_trend.columns:
        df_genre_trend = df_genre_trend.dropna(subset=['year_added'])
        df_genre_trend['year_added'] = df_genre_trend['year_added'].astype(int)
        
        fig2 = px.line(
            df_genre_trend.groupby(['year_added', 'Type']).size().reset_index(name='Count'),
            x='year_added',
            y='Count',
            color='Type',
            title='Top Genres Trending Over Time',
            color_discrete_sequence=px.colors.qualitative.Vivid
        )
        fig2.update_layout(template='plotly_dark',
                           xaxis_title='Year',
                           yaxis_title='Number of Titles')
        fig2.show()

# --- STEP 5: Top Countries Contributing Content ---
if 'Country' in df.columns:
    top_countries = df['Country'].value_counts().head(10).reset_index()
    top_countries.columns = ['Country', 'Count']
    
    fig3 = px.bar(
        top_countries,
        x='Count',
        y='Country',
        orientation='h',
        color='Count',
        color_continuous_scale='reds',
        title='Top 10 Countries Contributing Netflix Content',
        text='Count'
    )
    fig3.update_layout(template='plotly_dark',
                       xaxis_title='Number of Titles',
                       yaxis_title='',
                       yaxis=dict(categoryorder='total ascending'))
    fig3.show()

