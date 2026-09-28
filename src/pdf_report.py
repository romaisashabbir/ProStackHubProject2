from pathlib import Path

import matplotlib.pyplot as plt

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4

from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)

from reportlab.lib.enums import TA_CENTER

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image,
    PageBreak
)


def money(value):

    return f"Rs. {value:,.0f}"


def create_chart(
    labels,
    values,
    title,
    output_path,
    chart_type="bar"
):

    plt.figure(figsize=(8, 3.2))

    if chart_type == "line":

        plt.plot(
            labels,
            values,
            marker="o"
        )

    else:

        plt.bar(
            labels,
            values
        )

    plt.title(title)

    plt.xticks(
        rotation=30,
        ha="right"
    )

    plt.tight_layout()

    plt.savefig(
        output_path,
        dpi=150
    )

    plt.close()


def build_report(metrics, output_path):

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    chart_folder = (
        output_path.parent /
        "_charts"
    )

    chart_folder.mkdir(
        exist_ok=True
    )

    products = (
        metrics["product_revenue"]
        .head(8)
    )

    regions = (
        metrics["regional_revenue"]
    )

    monthly = (
        metrics["monthly_revenue"]
    )

    product_chart = (
        chart_folder /
        "products.png"
    )

    region_chart = (
        chart_folder /
        "regions.png"
    )

    monthly_chart = (
        chart_folder /
        "monthly.png"
    )

    create_chart(
        products["product"],
        products["revenue"],
        "Revenue by Top Products",
        product_chart
    )

    create_chart(
        regions["region"],
        regions["revenue"],
        "Revenue by Region",
        region_chart
    )

    create_chart(
        monthly["month"],
        monthly["revenue"],
        "Monthly Revenue",
        monthly_chart,
        "line"
    )

    document = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=24
    )

    heading_style = ParagraphStyle(
        "Heading",
        parent=styles["Heading2"],
        textColor=colors.HexColor(
            "#1f4e79"
        )
    )

    story = []

    story.append(
        Paragraph(
            "ReportBot",
            title_style
        )
    )

    story.append(
        Paragraph(
            "Automated Sales Analytics Report",
            styles["Normal"]
        )
    )

    story.append(
        Spacer(1, 20)
    )

    story.append(
        Paragraph(
            "Executive Summary",
            heading_style
        )
    )

    summary = [

        ["Metric", "Value"],

        [
            "Total Revenue",
            money(
                metrics["total_revenue"]
            )
        ],

        [
            "Total Orders",
            str(
                metrics["total_orders"]
            )
        ],

        [
            "Units Sold",
            str(
                metrics["total_units"]
            )
        ],

        [
            "Average Order Value",
            money(
                metrics["aov"]
            )
        ],

        [
            "Average Customer Value",
            money(
                metrics["customer_value"]
            )
        ]
    ]

    table = Table(
        summary,
        colWidths=[
            250,
            200
        ]
    )

    table.setStyle(
        TableStyle([

            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor(
                    "#1f4e79"
                )
            ),

            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.white
            ),

            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.lightgrey
            ),

            (
                "PADDING",
                (0, 0),
                (-1, -1),
                7
            )
        ])
    )

    story.append(table)

    story.append(
        Spacer(1, 15)
    )

    story.append(
        Image(
            str(monthly_chart),
            width=510,
            height=205
        )
    )

    story.append(
        Image(
            str(product_chart),
            width=510,
            height=205
        )
    )

    story.append(PageBreak())

    story.append(
        Paragraph(
            "Regional Performance",
            heading_style
        )
    )

    story.append(
        Image(
            str(region_chart),
            width=510,
            height=205
        )
    )

    story.append(
        Spacer(1, 15)
    )

    story.append(
        Paragraph(
            "Top Products",
            heading_style
        )
    )

    product_rows = [
        ["Product", "Revenue"]
    ]

    for _, row in products.iterrows():

        product_rows.append([
            row["product"],
            money(row["revenue"])
        ])

    product_table = Table(
        product_rows,
        colWidths=[
            250,
            200
        ]
    )

    product_table.setStyle(
        TableStyle([

            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor(
                    "#1f4e79"
                )
            ),

            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.white
            ),

            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.lightgrey
            ),

            (
                "PADDING",
                (0, 0),
                (-1, -1),
                7
            )
        ])
    )

    story.append(
        product_table
    )

    story.append(
        Spacer(1, 15)
    )

    story.append(
        Paragraph(
            "Monthly Growth",
            heading_style
        )
    )

    growth_rows = [
        [
            "Month",
            "Revenue",
            "MoM Growth"
        ]
    ]

    for _, row in monthly.iterrows():

        growth = metrics[
            "mom_growth"
        ].get(row["month"])

        growth_text = (
            "—"
            if growth is None
            else f"{growth:.1f}%"
        )

        growth_rows.append([
            row["month"],
            money(row["revenue"]),
            growth_text
        ])

    growth_table = Table(
        growth_rows,
        colWidths=[
            150,
            150,
            150
        ]
    )

    growth_table.setStyle(
        TableStyle([

            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor(
                    "#1f4e79"
                )
            ),

            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.white
            ),

            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.lightgrey
            ),

            (
                "PADDING",
                (0, 0),
                (-1, -1),
                7
            )
        ])
    )

    story.append(
        growth_table
    )

    document.build(story)

    # Delete temporary charts
    for chart in chart_folder.glob("*.png"):
        chart.unlink()

    chart_folder.rmdir()

    return output_path