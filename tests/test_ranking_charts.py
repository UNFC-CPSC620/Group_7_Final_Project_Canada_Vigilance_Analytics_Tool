import pandas as pd

from canada_vigilance.charts import create_ranking_chart


def test_chart_limits_categories_and_labels_report_counts():
    data = pd.DataFrame({"DRUGNAME": ["A", "B", "C"], "report_count": [3, 2, 1]})
    chart = create_ranking_chart(data, "DRUGNAME", "Top products", top_n=2)
    assert list(chart.data[0].y) == ["A", "B"]
    assert list(chart.data[0].x) == [3, 2]
    assert chart.layout.xaxis.title.text == "Reports mentioning each term"
    assert "multiple" in chart.layout.annotations[0].text


def test_empty_chart_explains_no_results():
    empty = pd.DataFrame(columns=["PT_NAME_ENG", "report_count"])
    chart = create_ranking_chart(empty, "PT_NAME_ENG", "Top reactions")
    assert not chart.data
    assert "No named terms" in chart.layout.annotations[0].text
