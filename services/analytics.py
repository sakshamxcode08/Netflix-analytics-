import pandas as pd
import json
import plotly.express as px
from services.data_loader import get_data

# Dark theme layout for Plotly
layout_opts = dict(
    plot_bgcolor='#141414',
    paper_bgcolor='#141414',
    font_color='#FFFFFF',
    margin=dict(t=40, l=10, r=10, b=10)
)
color_seq = ['#E50914', '#B81D24']


def get_kpis():
    """Calculates high-level KPIs for the dashboard."""
    df = get_data()
    if df.empty:
        return {}

    total_content = int(len(df))
    movies = int(len(df[df['type'] == 'Movie']))
    shows = int(len(df[df['type'] == 'TV Show']))

    # Average duration (excluding shows since they are in seasons)
    movie_df = df[df['type'] == 'Movie']
    avg_duration = round(
        movie_df['duration_minutes'].mean(),
        1) if not movie_df.empty else 0

    # Most active year
    active_year = int(df['year_added'].value_counts().idxmax()
                      ) if not df['year_added'].empty else "N/A"

    # Most common genre
    genres = df['listed_in'].str.split(', ').explode()
    common_genre = genres.value_counts().idxmax() if not genres.empty else "N/A"

    return {
        "Total Content": total_content,
        "Movies vs Shows": f"{movies} / {shows}",
        "Average Movie Duration": f"{avg_duration} min",
        "Most Active Year": active_year,
        "Most Common Genre": common_genre
    }


def get_dashboard_charts():
    """Generates all Plotly JSON charts for the dashboard."""
    df = get_data()
    if df.empty:
        return {}

    graphs = {}

    # 1. Content Growth Over Time
    year_counts = df['release_year'].value_counts(
    ).reset_index().sort_values('release_year')
    year_counts.columns = ['Year', 'Count']
    year_counts = year_counts[year_counts['Year'] >= 2000]
    fig1 = px.line(
        year_counts,
        x='Year',
        y='Count',
        title='Content Growth (Since 2000)',
        markers=True,
        color_discrete_sequence=['#E50914'])
    fig1.update_layout(**layout_opts)
    graphs["growth_chart"] = json.loads(fig1.to_json())

    # 2. Genre Distribution
    genres = df['listed_in'].str.split(', ').explode()
    top_genres = genres.value_counts().head(10).reset_index()
    top_genres.columns = ['Genre', 'Count']
    fig2 = px.bar(
        top_genres,
        x='Count',
        y='Genre',
        orientation='h',
        title='Top 10 Genres',
        color_discrete_sequence=['#E50914'])
    fig2.update_layout(
        yaxis={
            'categoryorder': 'total ascending'},
        **layout_opts)
    graphs["genre_chart"] = json.loads(fig2.to_json())

    # 3. Top Actors
    actors = df['cast'].str.split(', ').explode()
    actors = actors[actors != 'Unknown']
    top_actors = actors.value_counts().head(10).reset_index()
    top_actors.columns = ['Actor', 'Count']
    fig3 = px.bar(
        top_actors,
        x='Count',
        y='Actor',
        orientation='h',
        title='Top 10 Actors',
        color_discrete_sequence=['#E50914'])
    fig3.update_layout(
        yaxis={
            'categoryorder': 'total ascending'},
        **layout_opts)
    graphs["actors_chart"] = json.loads(fig3.to_json())

    # 4. Content Duration Histogram
    movie_df = df[df['type'] == 'Movie']
    movie_df = movie_df[movie_df['duration_minutes'] > 0]
    fig4 = px.histogram(
        movie_df,
        x='duration_minutes',
        nbins=30,
        title='Movie Duration Distribution',
        color_discrete_sequence=['#E50914'])
    fig4.update_layout(**layout_opts)
    graphs["duration_chart"] = json.loads(fig4.to_json())

    # 5. Type split
    type_counts = df['type'].value_counts().reset_index()
    type_counts.columns = ['Type', 'Count']
    fig5 = px.pie(
        type_counts,
        names='Type',
        values='Count',
        title='Movies vs TV Shows',
        color_discrete_sequence=color_seq,
        hole=0.4)
    fig5.update_layout(**layout_opts)
    graphs["type_chart"] = json.loads(fig5.to_json())

    return graphs


def get_insights():
    """Generates AI-like insights based on the data."""
    df = get_data()
    if df.empty:
        return []

    insights = []

    # Insight 1: Content dominance
    movies = len(df[df['type'] == 'Movie'])
    shows = len(df[df['type'] == 'TV Show'])
    ratio = round(movies / (shows if shows > 0 else 1), 1)
    insights.append(
        f"Netflix strongly favors Movies over TV Shows by a ratio of roughly <span>{ratio}:1</span>.")

    # Insight 2: Recent surge
    recent = len(df[df['release_year'] >= 2018])
    total = len(df)
    perc = round((recent / total) * 100) if total > 0 else 0
    insights.append(
        f"<span>{perc}%</span> of the entire catalog was released in or after 2018, highlighting a massive recent content acquisition push.")

    # Insight 3: Top Country
    countries = df['country'].str.split(', ').explode()
    countries = countries[countries != 'Unknown']
    top_c = countries.value_counts().idxmax()
    insights.append(
        f"The <span>{top_c}</span> remains the undisputed leader in Netflix content production globally.")

    # Insight 4: Short attention span?
    movie_df = df[df['type'] == 'Movie']
    short_movies = len(movie_df[(movie_df['duration_minutes'] > 0) & (
        movie_df['duration_minutes'] < 90)])
    short_perc = round((short_movies / len(movie_df)) *
                       100) if len(movie_df) > 0 else 0
    insights.append(
        f"A significant <span>{short_perc}%</span> of all movies have a runtime under 90 minutes.")

    return insights
