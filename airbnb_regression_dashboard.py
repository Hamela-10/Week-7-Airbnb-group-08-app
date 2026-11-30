import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
async def _():
    # Prepare browser dependencies
    import sys as _sys

    if _sys.platform == "emscripten":
        import micropip as _micropip
        await _micropip.install(["pingouin", "openpyxl"])

    browser_packages_ready = True
    return (browser_packages_ready,)


@app.cell
def _(browser_packages_ready, pd):
    base_url = "https://docs.google.com/spreadsheets/d/"
    doc_id = "1ecopK6oyyb4d_7-QLrCr8YlgFrCetHU7-VQfnYej7JY/"
    format_doc = "export/format=excel"

    url = base_url + doc_id + format_doc
    browser_packages_ready
    excel_file = pd.ExcelFile(url)
    return (excel_file,)


@app.cell
def _():
    import pandas as pd

    return (pd,)


@app.cell
def _(excel_file, pd):
    dfs = []

    for sheet in excel_file.sheet_names:
        _df = excel_file.parse(sheet)
        _df["city"] = sheet.split("_")[0]
        _df["type_of_day"] = sheet.split("_")[1]
        dfs.append(_df)

    df = pd.concat(dfs, ignore_index=True)
    return (df,)


@app.cell
def _(mo):
    group_members = mo.md("""
        <div style="
            background-color: #194535;
            color: white;
            padding: 18px 22px;
            border-radius: 12px;
            width: 100%;
        ">
            <div style="font-size: 12px; letter-spacing: 2px; margin-bottom: 10px;">
                GROUP 8
            </div>
            <div style="font-size: 20px; font-weight: bold; margin-bottom: 12px;">
                Contributing Members
            </div>
            <div style="font-size: 15px; line-height: 1.8;">
                Humphrey Chiranda<br>
                Aditi Parab<br>
                Shakti Murugan
            </div>
        </div>
        """)
    group_members
    return


@app.cell
def _(alt, g8_model_final, mo, np, p1_model3, pd):
    # Price-drivers chart

    _g8_labels = {
        "dist": "1 km farther from the city centre",
        "metro_dist": "1 km farther from a metro station",
        "person_capacity": "1 additional guest of capacity",
        "bedrooms": "1 additional bedroom",
        "type_of_day_weekends": "Weekend vs weekday stay",
    }

    _g8_effects = (
        g8_model_final.loc[
            p1_model3["names"].isin(_g8_labels), ["names", "coef"]
        ]
        .copy()
    )
    _g8_effects["Characteristic"] = _g8_effects["names"].map(_g8_labels)
    _g8_effects["Price difference"] = 100 * np.expm1(_g8_effects["coef"])
    _g8_effects["Estimate"] = _g8_effects["Price difference"].map(
        lambda value: f"{value:+.1f}%"
    )

    _g8_zero = (
        alt.Chart(pd.DataFrame({"zero": [0]}))
        .mark_rule(color="#94a3b8")
        .encode(x="zero:Q")
    )

    _g8_points = (
        alt.Chart(_g8_effects)
        .mark_circle(size=125, opacity=1)
        .encode(
            x=alt.X(
                "Price difference:Q",
                title="Estimated price difference (%)",
                scale=alt.Scale(zero=True),
            ),
            y=alt.Y("Characteristic:N", sort="-x", title=None),
            color=alt.condition(
                alt.datum["Price difference"] < 0,
                alt.value("#a84429"),
                alt.value("#146c63"),
            ),
            tooltip=["Characteristic:N", "Estimate:N"],
        )
    )

    _g8_value_labels = (
        _g8_points.mark_text(align="left", dx=9, fontSize=13)
        .encode(
            text="Estimate:N",
            color=alt.value("#334155"),
        )
    )

    mo.vstack([
        mo.md(
            "# Group 8 · Airbnb prices and gentrification\n\n"
            "**Stays cost an estimated 1.2% less for each additional "
            "kilometre from the city centre**, holding the model’s "
            "other predictors constant."
        ),
        (_g8_zero + _g8_points + _g8_value_labels)
        .properties(width=560, height=220)
        .configure_scale(continuousPadding=55),
    ])
    return


@app.cell
def _(alt, g8_model_final, mo, np, pd):
    # Room and host comparisons

    _g8_coefs = g8_model_final.set_index("names")["coef"]
    _g8_comparisons = pd.DataFrame({
        "Comparison": [
            "Entire home vs private room",
            "2–4 listings vs one listing",
            "More than 4 listings vs one listing",
        ],
        "Price change": 100 * np.expm1([
            -_g8_coefs["room_type_Private room"],
            _g8_coefs["multi"],
            _g8_coefs["biz"],
        ]),
    })
    _g8_comparisons["Label"] = _g8_comparisons["Price change"].map(
        lambda value: f"{value:+.1f}%"
    )

    _g8_chart = alt.Chart(_g8_comparisons).encode(
        x=alt.X(
            "Price change:Q",
            title="Estimated price difference (%)",
            scale=alt.Scale(zero=True),
        ),
        y=alt.Y("Comparison:N", sort=None, title=None),
    )

    mo.vstack([
        mo.md(
            "## Do entire homes and larger hosts charge more?\n\n"
            "Estimated differences for a two-night stay for two people, "
            "holding the model’s other predictors constant."
        ),
        (
            _g8_chart.mark_bar(color="#146c63", size=22)
            + _g8_chart.mark_text(align="left", dx=8, fontSize=13)
            .encode(text="Label:N")
        ).properties(width=560, height=145).configure_scale(continuousPadding=55),
        mo.md(
            "**Policy verdict.** Similar Airbnb offers tend to cost more closer "
            "to the centre. Hosts with more listings also tend to charge more. "
            "In the model that lets the room-type gap vary with distance, entire "
            "homes are estimated to cost **45.1% more** than private rooms at "
            "1 km from the centre and **57.8% more** at 5 km.\n\n"
            "These prices are for tourist stays. The single snapshot cannot show "
            "whether resident rents rose or whether residents were displaced."
        ),
    ])
    return


@app.cell
def _(df, mo, pd):
    mo.md("## 1. Dataset Inspection")

    p1_inspection = df.head()
    p1_info = pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str).values,
        "Missing Values": df.isna().sum().values,
        "Unique Values": df.nunique().values
    })

    print("Dataset shape:", df.shape)
    print("\nFirst five rows:")
    print(p1_inspection)
    print("\nDataset information:")
    print(p1_info)
    return


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell
def _(df, np, pd):
    p1_clean = df.copy()

    # Clean price column
    p1_clean["realSum"] = pd.to_numeric(
        p1_clean["realSum"], errors="coerce"
    )

    p1_clean = p1_clean[
        p1_clean["realSum"].notna() &
        (p1_clean["realSum"] > 0)
    ].copy()

    # Create log price
    p1_clean["log_price"] = np.log(
        p1_clean["realSum"]
    )

    # Numerical predictors
    p1_numeric_cols = [
        "person_capacity",
        "bedrooms",
        "dist",
        "metro_dist",
        "attr_index_norm",
        "rest_index_norm",
        "multi",
        "biz",
        "cleanliness_rating",
        "guest_satisfaction_overall"
    ]

    # Categorical predictors
    p1_categorical_cols = [
        "room_type",
        "host_is_superhost",
        "city",
        "type_of_day"
    ]

    # Keep columns available in the dataset
    p1_numeric_cols = [
        c for c in p1_numeric_cols
        if c in p1_clean.columns
    ]

    p1_categorical_cols = [
        c for c in p1_categorical_cols
        if c in p1_clean.columns
    ]

    # Convert numerical columns
    for col in p1_numeric_cols:
        p1_clean[col] = pd.to_numeric(
            p1_clean[col], errors="coerce"
        )

    # Remove missing values in selected variables
    p1_required = (
        ["log_price"] +
        p1_numeric_cols +
        p1_categorical_cols
    )

    p1_clean = p1_clean.dropna(
        subset=p1_required
    ).copy()

    print("Clean dataset:", p1_clean.shape)
    print("Numerical columns:", p1_numeric_cols)
    print("Categorical columns:", p1_categorical_cols)
    return p1_categorical_cols, p1_clean, p1_numeric_cols


@app.cell
def _():
    import altair as alt

    return (alt,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
 
    """)
    return


@app.cell
def _(mo):
    mo.md("")
    return


@app.cell
def _(alt, mo, p1_clean, pd):
    total_listings = len(p1_clean)
    average_price = p1_clean["realSum"].mean()
    median_price = p1_clean["realSum"].median()

    # A few very expensive listings make the price chart difficult to read.
    # We'll leave the top 1% out of this chart, but keep them in our analysis.

    price_limit = p1_clean["realSum"].quantile(0.99)
    price_data = p1_clean[p1_clean["realSum"] <= price_limit]

    # Count listings in price ranges before creating the charts.
    # This keeps the charts lightweight, even with a large dataset.
    price_counts = (
        price_data.assign(
            price_range=pd.cut(price_data["realSum"], bins=35)
        )
        .groupby("price_range", observed=True)
        .size()
        .reset_index(name="listings")
    )

    price_counts["price_range"] = price_counts["price_range"].astype(str)

    log_counts = (
        p1_clean.assign(
            price_range=pd.cut(p1_clean["log_price"], bins=35)
        )
        .groupby("price_range", observed=True)
        .size()
        .reset_index(name="listings")
    )

    log_counts["price_range"] = log_counts["price_range"].astype(str)

    # Show the distribution of original Airbnb prices
    price_hist = (
        alt.Chart(price_counts)
        .mark_bar(color="#2a78d6")
        .encode(
            x=alt.X("price_range:N", title="Airbnb price ranges"),
            y=alt.Y("listings:Q", title="Number of listings"),
            tooltip=["price_range", "listings"]
        )
        .properties(
            title="Distribution of Airbnb Prices",
            width=350,
            height=250
        )
    )

    # Show the distribution after applying the log transformation
    log_hist = (
        alt.Chart(log_counts)
        .mark_bar(color="#27866e")
        .encode(
            x=alt.X("price_range:N", title="Log price ranges"),
            y=alt.Y("listings:Q", title="Number of listings"),
            tooltip=["price_range", "listings"]
        )
        .properties(
            title="Distribution of Log Prices",
            width=350,
            height=250
        )
    )

    # Present the main price statistics alongside the charts

    price_overview = mo.md(f"""
    ## Understanding Airbnb Prices

    We have **{total_listings:,} listings** in our cleaned dataset.

    | Price measure | Amount |
    |---|---:|
    | Average price | €{average_price:,.2f} |
    | Median price | €{median_price:,.2f} |

    The average is higher than the median when expensive listings pull
    the average upwards.

    The log transformation reduces the influence of very high prices
    and helps us analyse price differences using regression.
    """)

    mo.vstack([
        price_overview,
        mo.hstack([price_hist, log_hist], gap=2)
    ])#written partially by ai
    return


@app.cell
def _():
    import numpy as np

    return (np,)


@app.cell
def _(np, p1_clean, p1_numeric_cols):
    p1_corr = p1_clean[p1_numeric_cols].corr()

    p1_corr_pairs = (
        p1_corr.where(
            np.triu(np.ones(p1_corr.shape), k=1).astype(bool)
        )
        .stack()
        .reset_index()
    )

    p1_corr_pairs.columns = [
        "Variable 1",
        "Variable 2",
        "Correlation"
    ]

    p1_corr_pairs["Absolute Correlation"] = (
        p1_corr_pairs["Correlation"].abs()
    )

    p1_strong_corr = p1_corr_pairs[
        p1_corr_pairs["Absolute Correlation"] >= 0.70
    ].sort_values(
        "Absolute Correlation",
        ascending=False
    )
    return (p1_corr,)


@app.cell
def _(alt, mo, p1_corr):
    correlation_labels = {
        "person_capacity": "Guest capacity",
        "bedrooms": "Bedrooms",
        "dist": "Distance to centre",
        "metro_dist": "Distance to metro",
        "attr_index_norm": "Attractions nearby",
        "rest_index_norm": "Restaurants nearby",
        "multi": "Multiple listings",
        "biz": "Business host",
        "cleanliness_rating": "Cleanliness",
        "guest_satisfaction_overall": "Guest satisfaction"
    }

    # Prepare the correlation values for the heatmap
    correlation_data = (
        p1_corr
        .rename(index=correlation_labels, columns=correlation_labels)
        .rename_axis("Variable")
        .reset_index()
        .melt(
            id_vars="Variable",
            var_name="Compared with",
            value_name="Correlation"
        )
    )

    variable_order = list(correlation_labels.values())

    # Draw the heatmap
    heatmap = (
        alt.Chart(correlation_data)
        .mark_rect()
        .encode(
            x=alt.X(
                "Compared with:N",
                sort=variable_order,
                title=None,
                axis=alt.Axis(labelAngle=-45)
            ),
            y=alt.Y(
                "Variable:N",
                sort=variable_order,
                title=None
            ),
            color=alt.Color(
                "Correlation:Q",
                scale=alt.Scale(
                    domain=[-1, 0, 1],
                    range=["#d95f5f", "#f5f3ef", "#27866e"]
                ),
                legend=alt.Legend(title="Correlation")
            ),
            tooltip=[
                "Variable",
                "Compared with",
                alt.Tooltip("Correlation:Q", format=".2f")
            ]
        )
        .properties(
            title="Correlation Between Airbnb Listing Characteristics",
            width=550,
            height=450
        )
    )

    # Add the correlation numbers inside each square
    heatmap_labels = (
        alt.Chart(correlation_data)
        .mark_text(fontSize=10)
        .encode(
            x=alt.X("Compared with:N", sort=variable_order),
            y=alt.Y("Variable:N", sort=variable_order),
            text=alt.Text("Correlation:Q", format=".2f"),
            color=alt.value("#222222")
        )
    )

    mo.vstack([
        heatmap + heatmap_labels
    ])
    return


@app.cell
def _(mo):
    correlation_findings = mo.md("""
    ## Key Correlation Findings

    - **Guest capacity & bedrooms (0.56):** More bedrooms are associated with higher guest capacity.
    - **Distance to centre & metro (0.56):** Both distances tend to increase together.
    - **Cleanliness & guest satisfaction (0.71):** Cleaner listings tend to receive higher satisfaction ratings.
    - **Distance to centre & restaurants (-0.47):** Listings further from the centre tend to have lower restaurant proximity scores.

    These relationships help us identify overlapping predictors when building our regression models.

    *Correlation does not imply causation.*
    """)

    correlation_findings
    return


@app.cell
def _(p1_categorical_cols, p1_clean, p1_numeric_cols, pd):
    def _():
        p1_raw_predictors = (
            p1_numeric_cols + p1_categorical_cols
        )

        # Create dummy variables
        p1_X_all = pd.get_dummies(
            p1_clean[p1_raw_predictors],
            columns=p1_categorical_cols,
            drop_first=True,
            dtype=int
        )

        # Target variable
        p1_y = p1_clean["log_price"]

        print("Predictor columns:")
        print(p1_X_all.columns.tolist())

        print("\nReference categories:")
        for col in p1_categorical_cols:
            print(
                col,
                "->",
                p1_clean[col].value_counts().index[0],
                "(reference category is the dropped dummy)"
            )
        return print("\nPredictor matrix shape:", p1_X_all.shape)


    _()
    return


@app.cell
def _(p1_categorical_cols, p1_clean, p1_numeric_cols, pd):
    # Combine numerical and categorical predictors
    p1_raw_predictors = (
        p1_numeric_cols + p1_categorical_cols
    )

    # Create dummy variables
    p1_X_all = pd.get_dummies(
        p1_clean[p1_raw_predictors],
        columns=p1_categorical_cols,
        drop_first=True,
        dtype=int
    )

    # Target variable
    p1_y = p1_clean["log_price"]

    print("Dummy variables created successfully!")
    print("Predictor columns:")
    print(p1_X_all.columns.tolist())

    print("\nPredictor matrix shape:", p1_X_all.shape)
    print("Target variable shape:", p1_y.shape)
    return p1_X_all, p1_y


@app.cell
def _(browser_packages_ready, p1_X_all, p1_y, pd):
    browser_packages_ready
    import pingouin as pg
    # Identify groups of predictors
    p1_property_cols = [
        c for c in ["person_capacity", "bedrooms"]
        if c in p1_X_all.columns
    ]

    p1_room_cols = [
        c for c in p1_X_all.columns
        if c.startswith("room_type_")
    ]

    p1_location_cols = [
        c for c in [
            "dist",
            "metro_dist",
            "attr_index_norm",
            "rest_index_norm"
        ]
        if c in p1_X_all.columns
    ]

    # Model 1: Property characteristics
    p1_model1_cols = (
        p1_property_cols + p1_room_cols
    )

    # Model 2: Add location characteristics
    p1_model2_cols = (
        p1_model1_cols + p1_location_cols
    )

    # Model 3: All selected predictors
    p1_model3_cols = p1_X_all.columns.tolist()

    # Fit the regression models
    p1_model1 = pg.linear_regression(
        p1_X_all[p1_model1_cols],
        p1_y
    )

    p1_model2 = pg.linear_regression(
        p1_X_all[p1_model2_cols],
        p1_y
    )

    p1_model3 = pg.linear_regression(
        p1_X_all[p1_model3_cols],
        p1_y
    )

    # Compare model performance
    p1_model_comparison = pd.DataFrame({
        "Model": [
            "Model 1: Property",
            "Model 2: Property + Location",
            "Model 3: Full Model"
        ],
        "R-squared": [
            p1_model1["r2"].iloc[0],
            p1_model2["r2"].iloc[0],
            p1_model3["r2"].iloc[0]
        ],
        "Adjusted R-squared": [
            p1_model1["adj_r2"].iloc[0],
            p1_model2["adj_r2"].iloc[0],
            p1_model3["adj_r2"].iloc[0]
        ]
    })

    print("MODEL COMPARISON")
    print(p1_model_comparison.round(4))

    print("\nFULL REGRESSION RESULTS")
    print(p1_model3.round(4))
    return (p1_model3,)


@app.cell
def _(np, p1_model3):
    p1_results = p1_model3.copy()

    # Convert log-price coefficients into percentages
    p1_results["Percentage Effect"] = (
        np.expm1(p1_results["coef"]) * 100
    )

    # Mark statistical significance
    p1_results["Significance"] = np.select(
        [
            p1_results["pval"] < 0.01,
            p1_results["pval"] < 0.05
        ],
        [
            "Highly significant",
            "Significant"
        ],
        default="Not significant"
    )

    # Round the results for presentation
    p1_results_display = p1_results[
        [
            "names",
            "coef",
            "Percentage Effect",
            "pval",
            "Significance"
        ]
    ].round(4)

    print("REGRESSION COEFFICIENT INTERPRETATION")
    print(p1_results_display.to_string(index=False))
    return


@app.cell
def _(alt, mo, p1_X_all, p1_model3, p1_y, pd):
    model_coefficients = p1_model3.set_index("names")["coef"]

    # Calculate predicted log prices
    predicted_price = (
        model_coefficients["Intercept"]
        + p1_X_all @ model_coefficients.drop("Intercept")
    )

    # Calculate the prediction errors for all listings
    residual_data = pd.DataFrame({
        "Actual": p1_y,
        "Predicted": predicted_price,
        "Residual": p1_y - predicted_price
    })

    # Group residuals into ranges for the histogram
    residual_counts = (
        residual_data.assign(
            residual_range=pd.cut(
                residual_data["Residual"],
                bins=35
            )
        )
        .groupby("residual_range", observed=True)
        .size()
        .reset_index(name="listings")
    )

    residual_counts["residual_range"] = (
        residual_counts["residual_range"].astype(str)
    )

    # Show the distribution of prediction errors
    residual_hist = (
        alt.Chart(residual_counts)
        .mark_bar(color="#27866e")
        .encode(
            x=alt.X(
                "residual_range:N",
                title="Residual ranges"
            ),
            y=alt.Y(
                "listings:Q",
                title="Number of listings"
            ),
            tooltip=["residual_range", "listings"]
        )
        .properties(
            title="Distribution of Residuals",
            width=350,
            height=280
        )
    )

    # Use a sample of listings to make the scatterplot lighter
    residual_sample = residual_data.sample(
        n=min(5000, len(residual_data)),
        random_state=42
    )

    # Check whether errors follow a pattern
    residual_scatter = (
        alt.Chart(residual_sample)
        .mark_circle(size=15, opacity=0.3)
        .encode(
            x=alt.X(
                "Predicted:Q",
                title="Predicted log price"
            ),
            y=alt.Y(
                "Residual:Q",
                title="Residual"
            ),
            tooltip=["Actual", "Predicted", "Residual"]
        )
        .properties(
            title="Residuals vs Predicted Values",
            width=350,
            height=280
        )
    )

    # Add a reference line at zero
    residual_zero_line = (
        alt.Chart(pd.DataFrame({"zero": [0]}))
        .mark_rule(color="red", strokeDash=[5, 5])
        .encode(y="zero:Q")
    )

    mo.vstack([
        mo.md("""
        ## Checking Our Regression Model

        Residuals are the differences between actual and predicted log prices.

        - Positive: the model underestimated the price.
        - Negative: the model overestimated the price.
        - Near zero: the prediction was close to the actual value.

        The scatterplot uses a sample of 5,000 listings for readability.
        """),
        mo.hstack([
            residual_hist,
            residual_scatter + residual_zero_line
        ], gap=2)
    ])
    return


@app.cell
def _(mo):
    residual_explanation = mo.md("""Most residuals are concentrated around zero, indicating that the model makes reasonably close predictions for many listings. However, the distribution is right-skewed, suggesting that some expensive listings are underestimated.

    The residuals-versus-predicted plot shows no strong curved pattern, although the spread is not perfectly uniform and some large errors are present. This suggests that the model captures important price relationships, but its prediction errors are not entirely consistent.""")
    residual_explanation
    return


@app.cell
def _(alt, mo, np, p1_model3, pd):
    # Prepare the final model results
    price_drivers = p1_model3.copy()
    # Remove the intercept, city controls and weekday/weekend control
    price_drivers = price_drivers[
        (price_drivers["names"] != "Intercept")
        & (~price_drivers["names"].str.startswith("city_"))
        & (~price_drivers["names"].str.startswith("type_of_day_"))
    ].copy()
    # Convert coefficients into percentage price effects
    price_drivers["Price Effect (%)"] = (
        np.expm1(price_drivers["coef"]) * 100
    )
    # Make variable names easier to understand
    labels = {
        "person_capacity": "Guest capacity",
        "bedrooms": "Number of bedrooms",
        "dist": "Distance to centre",
        "metro_dist": "Distance to metro",
        "attr_index_norm": "Attractions nearby",
        "rest_index_norm": "Restaurants nearby",
        "multi": "Multiple listings",
        "biz": "Business host",
        "cleanliness_rating": "Cleanliness",
        "guest_satisfaction_overall": "Guest satisfaction",
        "room_type_Private room": "Private room",
        "room_type_Shared room": "Shared room",
        "host_is_superhost_True": "Superhost"
    }

    price_drivers["Characteristic"] = (
        price_drivers["names"].map(labels)
        .fillna(price_drivers["names"])
    )

    price_drivers["Direction"] = np.where(
        price_drivers["Price Effect (%)"] >= 0,
        "Higher price",
        "Lower price"
    )

    # Show the largest effects first
    price_drivers = price_drivers.sort_values(
        "Price Effect (%)"
    )

    # Create the price effects chart
    driver_chart = (
        alt.Chart(price_drivers)
        .mark_bar(cornerRadius=4, height=19)
        .encode(
            x=alt.X(
                "Price Effect (%):Q",
                title="Estimated price difference (%)"
            ),
            y=alt.Y(
                "Characteristic:N",
                sort=alt.SortField(
                    field="Price Effect (%)",
                    order="ascending"
                ),
                title=None
            ),
            color=alt.Color(
                "Direction:N",
                scale=alt.Scale(
                    domain=["Higher price", "Lower price"],
                    range=["#27866e", "#d95f5f"]
                ),
                legend=alt.Legend(title="Price association")
            ),
            tooltip=[
                "Characteristic",
                alt.Tooltip("Price Effect (%):Q", format=".2f"),
                alt.Tooltip("pval:Q", format=".4g")
            ]
        )
        .properties(
            title="What Drives Airbnb Prices?",
            width=550,
            height=350
        )
    )

    zero_line = (
        alt.Chart(pd.DataFrame({"zero": [0]}))
        .mark_rule(color="#555555", strokeDash=[4, 4])
        .encode(x="zero:Q")
    )

    mo.vstack([
        mo.md("""
        ## What Drives Airbnb Prices?

        The chart compares the estimated price effects of listing,
        location and host characteristics.

        **Green:** Associated with higher prices.

        **Red:** Associated with lower prices.

        Hover over the bars to see the estimated effect and p-value.
        """),
        driver_chart + zero_line
    ])
    return


@app.cell
def _(alt, mo, p1_clean):
    # Comparison of Airbnb prices by room type

    p2_room_summary = (
        p1_clean.groupby("room_type")
        .agg(
            Average_Price=("realSum", "mean"),
            Median_Price=("realSum", "median"),
            Number_of_Listings=("realSum", "count")
        )
        .reset_index()
        .round(2)
    )

    print(p2_room_summary)

    # Create graph
    p2_room_chart = alt.Chart(p2_room_summary).mark_bar().encode(
        x=alt.X("room_type:N", title="Room Type"),
        y=alt.Y("Median_Price:Q", title="Median Price (€)"),
        color="room_type:N",
        tooltip=[
            "room_type",
            "Median_Price",
            "Average_Price",
            "Number_of_Listings"
        ]
    ).properties(
        title="Airbnb Prices by Room Type",
        height=350
    )

    # Display graph
    apvrt = mo.vstack([
        mo.md("###  Room Type vs Airbnb Prices"),
        mo.ui.altair_chart(p2_room_chart)
    ])
    apvrt
    return


@app.cell
def _(alt, mo, p1_clean):
    #Distance from city centre vs price
    # Calculate correlation
    p2_distance_corr = p1_clean[
        ["dist", "log_price"]
    ].corr().iloc[0, 1]

    print(
        "Distance-price correlation:",
        round(p2_distance_corr, 4)
    )

    # Create scatterplot
    # Reduce chart output size
    _distance_plot = p1_clean[["city", "dist", "realSum"]].dropna()
    _distance_plot = _distance_plot[_distance_plot["realSum"] > 0]
    _distance_plot = _distance_plot.sample(
        n=min(2500, len(_distance_plot)),
        random_state=8
    )

    p2_distance_chart = alt.Chart(_distance_plot).mark_circle(
        opacity=0.3,
        size=25
    ).encode(
        x=alt.X(
            "dist:Q",
            title="Distance from City Centre (km)"
        ),
        y=alt.Y(
            "realSum:Q",
            title="Airbnb Price (€)",
            scale=alt.Scale(type="log")
        ),
        color="city:N",
        tooltip=["city", "dist", "realSum"]
    ).properties(
        title="Airbnb Prices vs Distance from City Centre",
        height=400
    )

    # Display graph
    dccvp = mo.vstack([
        mo.md("### Distance from City Centre vs Prices"),
        mo.md(f"**Correlation:** {p2_distance_corr:.3f}"),
        mo.ui.altair_chart(p2_distance_chart)
    ])
    dccvp
    return


@app.cell
def _(alt, mo, p1_clean):
    #Airbnb prices across 10 European cities
    p2_city_summary = (
        p1_clean.groupby("city")
        .agg(
            Average_Price=("realSum", "mean"),
            Median_Price=("realSum", "median"),
            Number_of_Listings=("realSum", "count")
        )
        .reset_index()
        .sort_values(
            "Median_Price",
            ascending=False
        )
        .round(2)
    )

    print(p2_city_summary)

    # Create graph
    p2_city_chart = alt.Chart(p2_city_summary).mark_bar().encode(
        x=alt.X(
            "Median_Price:Q",
            title="Median Price (€)"
        ),
        y=alt.Y(
            "city:N",
            sort="-x",
            title="European City"
        ),
        color=alt.Color("city:N", legend=None),
        tooltip=[
            "city",
            "Median_Price",
            "Average_Price",
            "Number_of_Listings"
        ]
    ).properties(
        title="Median Airbnb Prices Across European Cities",
        height=400
    )

    # Display graph
    mo.vstack([
        mo.md("## Airbnb Prices Across European Cities"),
        mo.ui.altair_chart(p2_city_chart)
    ])
    return


@app.cell
def _(alt, mo, p1_clean):
    # Compare weekday and weekend prices

    p2_day_summary = (
        p1_clean.groupby("type_of_day")
        .agg(
            Average_Price=("realSum", "mean"),
            Median_Price=("realSum", "median"),
            Number_of_Listings=("realSum", "count")
        )
        .reset_index()
        .round(2)
    )

    print(p2_day_summary)

    # Create graph
    p2_day_chart = alt.Chart(p2_day_summary).mark_bar().encode(
        x=alt.X(
            "type_of_day:N",
            title="Day Type"
        ),
        y=alt.Y(
            "Median_Price:Q",
            title="Median Price (€)"
        ),
        color="type_of_day:N",
        tooltip=[
            "type_of_day",
            "Median_Price",
            "Average_Price",
            "Number_of_Listings"
        ]
    ).properties(
        title="Airbnb Prices: Weekday vs Weekend",
        height=350
    )

    # Display graph
    wepvwk = mo.vstack([
        mo.md("### Weekday vs Weekend Prices"),
        mo.ui.altair_chart(p2_day_chart)
    ])
    wepvwk
    return


@app.cell
def _(mo, np, p1_X_all, p1_model3, p1_y, pd):
    # Refit after the correlation check

    import pingouin as _g8_pg

    g8_X_final = p1_X_all.drop(columns=["cleanliness_rating"])
    g8_model_final = _g8_pg.linear_regression(g8_X_final, p1_y)

    _g8_before = p1_model3.set_index("names")
    _g8_after = g8_model_final.set_index("names")
    _g8_terms = ["dist", "metro_dist", "bedrooms", "room_type_Private room", "multi", "biz"]

    mo.vstack([
        mo.md(
            f"**Adjusted R²** · Original {_g8_before['adj_r2'].iloc[0]:.4f} "
            f"→ Without cleanliness {_g8_after['adj_r2'].iloc[0]:.4f}"
        ),
        pd.DataFrame({
            "Original price difference (%)": 100 * np.expm1(_g8_before.loc[_g8_terms, "coef"]),
            "Refitted price difference (%)": 100 * np.expm1(_g8_after.loc[_g8_terms, "coef"]),
        }).round(2),
    ])
    return g8_X_final, g8_model_final


@app.cell
def _(g8_X_final, np, p1_y, pd):
    # Room type and distance interaction

    import pingouin as _g8_pg

    _g8_x = g8_X_final.copy()
    _g8_x["dist"] = _g8_x["dist"] - 1

    for _g8_room in ["Private room", "Shared room"]:
        _g8_dummy = f"room_type_{_g8_room}"
        _g8_x[f"{_g8_room} × distance"] = _g8_x[_g8_dummy] * _g8_x["dist"]

    _g8_fit = _g8_pg.linear_regression(_g8_x, p1_y).set_index("names")
    _g8_km = np.array([1, 5])
    _g8_gap = (
        _g8_fit.loc["room_type_Private room", "coef"]
        + (_g8_km - 1) * _g8_fit.loc["Private room × distance", "coef"]
    )

    pd.DataFrame({
        "Distance from centre (km)": _g8_km,
        "Entire-home premium over private room (%)": (100 * np.expm1(-_g8_gap)).round(1),
    })
    return


@app.cell
def _(alt, g8_X_final, g8_model_final, mo, np, p1_y, pd):
    # Refitted-model residual check

    _g8_coef = g8_model_final.set_index("names")["coef"]
    _g8_slopes = _g8_coef.drop("Intercept")
    _g8_fitted = _g8_coef["Intercept"] + g8_X_final[_g8_slopes.index] @ _g8_slopes

    _g8_errors = pd.DataFrame({
        "Fitted": _g8_fitted,
        "Residual": p1_y - _g8_fitted,
    })

    _g8_counts, _g8_edges = np.histogram(_g8_errors["Residual"], bins=40)
    _g8_bins = pd.DataFrame({
        "Left": _g8_edges[:-1],
        "Right": _g8_edges[1:],
        "Offers": _g8_counts,
    })

    _g8_hist = alt.Chart(_g8_bins).mark_bar(color="#146c63").encode(
        x=alt.X("Left:Q", title="Residual (log price)"),
        x2="Right:Q",
        y="Offers:Q",
        y2=alt.Y2(datum=0),
    ).properties(height=210, title="Distribution of residuals")


    _g8_sample = _g8_errors.sample(min(2500, len(_g8_errors)), random_state=8)
    _g8_scatter = alt.Chart(_g8_sample).mark_circle(
        color="#146c63", opacity=0.25, size=15
    ).encode(
        x=alt.X("Fitted:Q", title="Fitted log price", scale=alt.Scale(zero=False)),
        y=alt.Y("Residual:Q", title="Residual (log price)"),
    )
    _g8_zero = alt.Chart(pd.DataFrame({"Zero": [0]})).mark_rule(
        color="#a84429", strokeDash=[5, 4]
    ).encode(y="Zero:Q")

    mo.vstack([
        mo.md(
            "## How well does the model fit?\n\n"
            f"Mean residual **{_g8_errors['Residual'].mean():.3f}** "
            f"· Skewness **{_g8_errors['Residual'].skew():.2f}**"
        ),
        _g8_hist,
        (_g8_scatter + _g8_zero).properties(height=210, title="Residuals vs fitted prices"),
    ])

    mo.vstack([
        mo.md(
            "## How well does the model fit?\n\n"
            f"Mean residual **{_g8_errors['Residual'].mean():.3f}** "
            f"· Skewness **{_g8_errors['Residual'].skew():.2f}**"
        ),
        _g8_hist,
        (_g8_scatter + _g8_zero).properties(
            height=210, title="Residuals vs fitted prices"
        ),
        mo.md(
            "Most errors cluster near zero. The longer right tail shows that "
            "some offers cost substantially more than the model predicted. "
            "The scatterplot shows no obvious curve, and the spread of errors "
            "varies somewhat across fitted prices."
        ),
    ])
    return


if __name__ == "__main__":
    app.run()
