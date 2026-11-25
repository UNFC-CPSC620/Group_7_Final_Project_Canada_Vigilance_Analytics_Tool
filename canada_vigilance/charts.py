"""Ranking figures for the Canada Vigilance dashboard."""

import plotly.express as px
import plotly.graph_objects as go


def create_ranking_chart(data, category, title, top_n=10):
    """Display up to top_n ranked terms from a ranking results table."""
    if top_n < 1:
        raise ValueError("top_n must be positive")

    chart_data = data.head(top_n)
    if chart_data.empty:
        figure = go.Figure()
        figure.update_layout(title=title, xaxis_visible=False, yaxis_visible=False)
        figure.add_annotation(
            text="No named terms match the selected reports.",
            x=0.5, y=0.5, xref="paper", yref="paper", showarrow=False,
        )
        return figure

    figure = px.bar(
        chart_data, x="report_count", y=category, orientation="h",
        title=title, text="report_count",
        labels={"report_count": "Reports mentioning each term", category: "Reported term"},
    )
    figure.update_yaxes(
        type="category", categoryorder="array",
        categoryarray=chart_data[category].iloc[::-1].tolist(),
    )
    figure.update_xaxes(rangemode="tozero", tickformat=",d")
    figure.update_layout(margin=dict(b=110))
    figure.add_annotation(
        text="A report can mention multiple terms.<br>Adding the category counts can exceed the number of unique reports.",
        x=0, y=0, xref="paper", yref="paper", yshift=-65,
        yanchor="top", xanchor="left", showarrow=False, align="left",
    )
    return figure
