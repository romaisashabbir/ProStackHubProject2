def calculate(df):

    data = df.copy()

    # Revenue
    data["revenue"] = (
        data["quantity"] *
        data["unit_price"]
    )

    # Month
    data["month"] = (
        data["order_date"]
        .dt.to_period("M")
        .astype(str)
    )

    # Basic metrics
    total_revenue = float(
        data["revenue"].sum()
    )

    total_orders = int(
        data["order_id"].nunique()
    )

    total_units = int(
        data["quantity"].sum()
    )

    aov = (
        total_revenue / total_orders
        if total_orders
        else 0
    )

    # Daily revenue
    daily_revenue = (
        data
        .groupby(data["order_date"].dt.date)["revenue"]
        .sum()
        .reset_index()
    )

    # Weekly revenue
    weekly_revenue = (
        data
        .set_index("order_date")
        .resample("W")["revenue"]
        .sum()
        .reset_index()
    )

    # Product revenue
    product_revenue = (
        data
        .groupby("product", as_index=False)["revenue"]
        .sum()
        .sort_values(
            "revenue",
            ascending=False
        )
    )

    # Regional revenue
    regional_revenue = (
        data
        .groupby("region", as_index=False)["revenue"]
        .sum()
        .sort_values(
            "revenue",
            ascending=False
        )
    )

    # Monthly revenue
    monthly_revenue = (
        data
        .groupby("month")["revenue"]
        .sum()
        .sort_index()
    )

    # Month-over-month growth
    mom_growth = {}

    previous = None

    for month, value in monthly_revenue.items():

        if previous in (None, 0):

            mom_growth[month] = None

        else:

            growth = (
                (value - previous)
                / previous
                * 100
            )

            mom_growth[month] = growth

        previous = value

    # Customer value
    customer_revenue = (
        data
        .groupby("customer_id")["revenue"]
        .sum()
    )

    customer_value = (
        float(customer_revenue.mean())
        if len(customer_revenue)
        else 0
    )

    return {

        "data": data,

        "total_revenue":
            total_revenue,

        "total_orders":
            total_orders,

        "total_units":
            total_units,

        "aov":
            aov,

        "daily_revenue":
            daily_revenue,

        "weekly_revenue":
            weekly_revenue,

        "product_revenue":
            product_revenue,

        "regional_revenue":
            regional_revenue,

        "monthly_revenue":
            monthly_revenue.reset_index(
                name="revenue"
            ),

        "mom_growth":
            mom_growth,

        "customer_value":
            customer_value
    }