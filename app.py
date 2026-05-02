from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


BASE_DIR = Path(__file__).resolve().parent
DRINKS_EXPANDED_PATH = BASE_DIR / "starbucks_drinkMenu_expanded.csv"
DRINKS_NUTRITION_PATH = BASE_DIR / "starbucks-menu-nutrition-drinks.csv"
FOOD_NUTRITION_PATH = BASE_DIR / "starbucks-menu-nutrition-food.csv"

PALETTE = {
    "primary": "#00704A",
    "secondary": "#1E3932",
    "accent": "#CBA258",
    "light": "#D4E9E2",
    "danger": "#B4412D",
    "bg": "#F7F4EF",
    "surface": "#FFFFFF",
    "ink": "#1E3932",
    "muted": "#66756E",
}

CATEGORY_COLORS = [
    "#00704A",
    "#CBA258",
    "#3B7EA1",
    "#B4412D",
    "#6B5B95",
    "#2F8F83",
    "#A05A2C",
    "#4E6E58",
    "#8A6F3D",
]


st.set_page_config(
    page_title="Starbucks Nutrition Dashboard",
    page_icon=":coffee:",
    layout="wide",
    initial_sidebar_state="expanded",
)


def clean_numeric_col(series: pd.Series, fill_value: float = 0.0) -> pd.Series:
    return pd.to_numeric(series, errors="coerce").fillna(fill_value)


@st.cache_data(show_spinner=False)
def load_drinks_expanded(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip()
    return clean_drinks(df)


@st.cache_data(show_spinner=False)
def load_drinks_nutrition(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df = df.rename(columns={df.columns[0]: "Beverage"})
    for col in df.columns:
        if col != "Beverage":
            df[col] = clean_numeric_col(df[col].replace("-", np.nan))
    return df


@st.cache_data(show_spinner=False)
def load_food_nutrition(path: Path) -> pd.DataFrame:
    try:
        df = pd.read_csv(path, encoding="utf-8-sig")
    except UnicodeError:
        df = pd.read_csv(path, encoding="utf-16")

    df = df.rename(columns={df.columns[0]: "Food_Item"})
    rename_map = {
        " Calories": "Calories",
        " Fat (g)": "Fat_g",
        " Carb. (g)": "Carb_g",
        " Fiber (g)": "Fiber_g",
        " Protein (g)": "Protein_g",
        "Fat (g)": "Fat_g",
        "Carb. (g)": "Carb_g",
        "Fiber (g)": "Fiber_g",
        "Protein (g)": "Protein_g",
    }
    df = df.rename(columns=rename_map)
    df.columns = df.columns.str.strip()

    expected = ["Food_Item", "Calories", "Fat_g", "Carb_g", "Fiber_g", "Protein_g"]
    df = df[[col for col in expected if col in df.columns]].copy()
    df["Food_Item"] = df["Food_Item"].astype(str).str.strip()
    for col in [c for c in expected if c != "Food_Item" and c in df.columns]:
        df[col] = clean_numeric_col(df[col].replace("-", np.nan))
    return df.dropna(subset=["Calories"]).reset_index(drop=True)


def clean_drinks(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].astype(str).str.strip()

    if "Caffeine (mg)" in df.columns:
        df["Caffeine (mg)"] = clean_numeric_col(
            df["Caffeine (mg)"].replace({"Varies": np.nan, "varies": np.nan})
        )

    numeric_cols = [
        "Calories",
        "Total Fat (g)",
        "Trans Fat (g)",
        "Saturated Fat (g)",
        "Sodium (mg)",
        "Total Carbohydrates (g)",
        "Cholesterol (mg)",
        "Dietary Fibre (g)",
        "Sugars (g)",
        "Protein (g)",
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = clean_numeric_col(df[col])

    percent_cols = ["Vitamin A (% DV)", "Vitamin C (% DV)", "Calcium (% DV)", "Iron (% DV)"]
    for col in percent_cols:
        if col in df.columns:
            df[col] = clean_numeric_col(df[col].astype(str).str.replace("%", "", regex=False))

    return df.dropna(subset=["Calories"]).reset_index(drop=True)


def apply_plot_style(fig: go.Figure, title: str) -> go.Figure:
    fig.update_layout(
        title={"text": title, "x": 0.02, "font": {"size": 20, "color": PALETTE["secondary"]}},
        template="plotly_white",
        paper_bgcolor=PALETTE["surface"],
        plot_bgcolor=PALETTE["surface"],
        font={"family": "Arial, sans-serif", "size": 13, "color": PALETTE["ink"]},
        margin={"l": 35, "r": 25, "t": 70, "b": 45},
        legend_title_text="",
    )
    return fig


def format_kpi(value: float, suffix: str = "") -> str:
    if pd.isna(value):
        return "0"
    if float(value).is_integer():
        return f"{int(value):,}{suffix}"
    return f"{value:,.1f}{suffix}"


def filter_drinks(df: pd.DataFrame, categories: list[str], preparations: list[str], max_calories: int) -> pd.DataFrame:
    filtered = df.copy()
    if categories:
        filtered = filtered[filtered["Beverage_category"].isin(categories)]
    if preparations:
        filtered = filtered[filtered["Beverage_prep"].isin(preparations)]
    filtered = filtered[filtered["Calories"] <= max_calories]
    return filtered


def top_items_chart(df: pd.DataFrame, metric: str, top_n: int) -> go.Figure:
    data = (
        df.nlargest(top_n, metric)[["Beverage", "Beverage_category", "Beverage_prep", metric]]
        .sort_values(metric)
        .copy()
    )
    data["Label"] = data["Beverage"] + " (" + data["Beverage_prep"] + ")"
    fig = px.bar(
        data,
        x=metric,
        y="Label",
        color="Beverage_category",
        orientation="h",
        color_discrete_sequence=CATEGORY_COLORS,
        hover_data=["Beverage_category", "Beverage_prep"],
        text=metric,
    )
    fig.update_traces(texttemplate="%{text:.0f}", textposition="outside", cliponaxis=False)
    fig.update_yaxes(title="")
    return apply_plot_style(fig, f"Top {top_n} drinks by {metric}")


def category_average_chart(df: pd.DataFrame, metric: str) -> go.Figure:
    data = (
        df.groupby("Beverage_category", as_index=False)[metric]
        .mean()
        .round(1)
        .sort_values(metric, ascending=False)
    )
    fig = px.bar(
        data,
        x="Beverage_category",
        y=metric,
        color="Beverage_category",
        color_discrete_sequence=CATEGORY_COLORS,
        text=metric,
    )
    fig.update_traces(texttemplate="%{text:.1f}", textposition="outside", cliponaxis=False)
    fig.update_layout(showlegend=False)
    fig.update_xaxes(title="", tickangle=-25)
    return apply_plot_style(fig, f"Average {metric} by beverage category")


def sugar_calorie_chart(df: pd.DataFrame) -> go.Figure:
    fig = px.scatter(
        df,
        x="Sugars (g)",
        y="Calories",
        color="Beverage_category",
        size="Caffeine (mg)",
        color_discrete_sequence=CATEGORY_COLORS,
        hover_name="Beverage",
        hover_data=["Beverage_prep", "Protein (g)", "Total Fat (g)"],
        opacity=0.78,
    )
    fig.update_traces(marker={"line": {"width": 0.5, "color": "white"}})
    return apply_plot_style(fig, "Sugar, calories, and caffeine relationship")


def distribution_chart(df: pd.DataFrame) -> go.Figure:
    fig = px.box(
        df,
        x="Beverage_category",
        y="Calories",
        color="Beverage_category",
        points="outliers",
        color_discrete_sequence=CATEGORY_COLORS,
    )
    fig.update_layout(showlegend=False)
    fig.update_xaxes(title="", tickangle=-25)
    return apply_plot_style(fig, "Calorie distribution by category")


def food_vs_drinks_chart(drinks: pd.DataFrame, food: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Box(y=drinks["Calories"], name="Drinks", marker_color=PALETTE["primary"], boxmean=True))
    fig.add_trace(go.Box(y=food["Calories"], name="Food", marker_color=PALETTE["accent"], boxmean=True))
    fig.add_hline(
        y=drinks["Calories"].mean(),
        line_dash="dot",
        line_color=PALETTE["primary"],
        annotation_text=f"Drink avg: {drinks['Calories'].mean():.0f}",
    )
    fig.add_hline(
        y=food["Calories"].mean(),
        line_dash="dot",
        line_color=PALETTE["accent"],
        annotation_text=f"Food avg: {food['Calories'].mean():.0f}",
    )
    fig.update_yaxes(title="Calories")
    return apply_plot_style(fig, "Food vs drink calorie distribution")


def radar_chart(df: pd.DataFrame, beverages: list[str]) -> go.Figure:
    metrics = ["Calories", "Sugars (g)", "Caffeine (mg)", "Protein (g)", "Total Fat (g)"]
    subset = df[df["Beverage"].isin(beverages)][["Beverage"] + metrics].drop_duplicates("Beverage")
    fig = go.Figure()

    for index, row in subset.iterrows():
        values = []
        for metric in metrics:
            max_value = df[metric].max()
            values.append(round((row[metric] / max_value) * 100, 1) if max_value else 0)
        fig.add_trace(
            go.Scatterpolar(
                r=values + [values[0]],
                theta=metrics + [metrics[0]],
                fill="toself",
                name=row["Beverage"][:32],
                line={"color": CATEGORY_COLORS[index % len(CATEGORY_COLORS)]},
                opacity=0.68,
            )
        )

    fig.update_layout(polar={"radialaxis": {"visible": True, "range": [0, 100]}})
    return apply_plot_style(fig, "Normalized nutrition comparison")


def render_css() -> None:
    st.markdown(
        f"""
        <style>
        .stApp {{
            background: {PALETTE["bg"]};
        }}
        [data-testid="stSidebar"] {{
            background: #f1eee7;
        }}
        .block-container {{
            padding-top: 1.8rem;
        }}
        .hero {{
            background: linear-gradient(120deg, {PALETTE["secondary"]}, {PALETTE["primary"]});
            color: white;
            padding: 26px 30px;
            border-radius: 8px;
            margin-bottom: 18px;
        }}
        .hero h1 {{
            margin: 0 0 8px;
            font-size: 2.1rem;
            letter-spacing: 0;
        }}
        .hero p {{
            margin: 0;
            color: #E5F3EE;
            font-size: 1rem;
        }}
        .insight {{
            background: {PALETTE["surface"]};
            border-left: 5px solid {PALETTE["primary"]};
            padding: 14px 16px;
            border-radius: 8px;
            min-height: 112px;
            box-shadow: 0 1px 8px rgba(30, 57, 50, 0.08);
        }}
        .insight .label {{
            color: {PALETTE["muted"]};
            font-size: 0.86rem;
            margin-bottom: 6px;
        }}
        .insight .value {{
            color: {PALETTE["ink"]};
            font-size: 1.05rem;
            font-weight: 700;
            line-height: 1.25;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def insight_card(label: str, value: str, detail: str = "") -> None:
    st.markdown(
        f"""
        <div class="insight">
            <div class="label">{label}</div>
            <div class="value">{value}</div>
            <div class="label">{detail}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    render_css()

    drinks = load_drinks_expanded(DRINKS_EXPANDED_PATH)
    drinks_nutrition = load_drinks_nutrition(DRINKS_NUTRITION_PATH)
    food = load_food_nutrition(FOOD_NUTRITION_PATH)

    max_calories_available = int(drinks["Calories"].max())
    all_categories = sorted(drinks["Beverage_category"].dropna().unique().tolist())
    all_preparations = sorted(drinks["Beverage_prep"].dropna().unique().tolist())

    with st.sidebar:
        st.header("Filters")
        categories = st.multiselect("Beverage categories", all_categories, default=all_categories)
        preparations = st.multiselect("Preparation styles", all_preparations, default=all_preparations)
        max_calories = st.slider("Maximum calories", 0, max_calories_available, max_calories_available, step=10)
        metric = st.selectbox(
            "Primary metric",
            ["Calories", "Sugars (g)", "Caffeine (mg)", "Protein (g)", "Total Fat (g)", "Sodium (mg)"],
        )
        top_n = st.slider("Top items to show", 5, 30, 10)

    filtered = filter_drinks(drinks, categories, preparations, max_calories)

    st.markdown(
        """
        <div class="hero">
            <h1>Starbucks Nutrition Dashboard</h1>
            <p>Explore drinks and food by calories, sugar, caffeine, protein, preparation style, and category.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if filtered.empty:
        st.warning("No drinks match the current filters. Widen the sidebar filters to continue.")
        return

    highest_calorie = filtered.loc[filtered["Calories"].idxmax()]
    sweetest = filtered.loc[filtered["Sugars (g)"].idxmax()]
    most_caffeinated = filtered.loc[filtered["Caffeine (mg)"].idxmax()]

    kpi_cols = st.columns(4)
    with kpi_cols[0]:
        st.metric("Filtered drinks", f"{len(filtered):,}", f"{len(filtered['Beverage'].unique()):,} unique beverages")
    with kpi_cols[1]:
        st.metric("Average calories", format_kpi(filtered["Calories"].mean()), "per drink/prep row")
    with kpi_cols[2]:
        st.metric("Average sugar", format_kpi(filtered["Sugars (g)"].mean(), " g"))
    with kpi_cols[3]:
        st.metric("Average caffeine", format_kpi(filtered["Caffeine (mg)"].mean(), " mg"))

    insight_cols = st.columns(3)
    with insight_cols[0]:
        insight_card(
            "Highest calorie drink",
            f"{highest_calorie['Beverage']} ({format_kpi(highest_calorie['Calories'])} kcal)",
            str(highest_calorie["Beverage_category"]),
        )
    with insight_cols[1]:
        insight_card(
            "Sweetest drink",
            f"{sweetest['Beverage']} ({format_kpi(sweetest['Sugars (g)'], ' g')})",
            str(sweetest["Beverage_prep"]),
        )
    with insight_cols[2]:
        insight_card(
            "Most caffeinated drink",
            f"{most_caffeinated['Beverage']} ({format_kpi(most_caffeinated['Caffeine (mg)'], ' mg')})",
            str(most_caffeinated["Beverage_prep"]),
        )

    overview_tab, nutrition_tab, compare_tab, data_tab = st.tabs(
        ["Overview", "Nutrition explorer", "Food comparison", "Data"]
    )

    with overview_tab:
        left, right = st.columns((1.15, 1))
        with left:
            st.plotly_chart(top_items_chart(filtered, metric, top_n), use_container_width=True)
        with right:
            st.plotly_chart(category_average_chart(filtered, metric), use_container_width=True)
        st.plotly_chart(distribution_chart(filtered), use_container_width=True)

    with nutrition_tab:
        left, right = st.columns((1, 1))
        with left:
            st.plotly_chart(sugar_calorie_chart(filtered), use_container_width=True)
        with right:
            default_beverages = filtered.nlargest(4, "Calories")["Beverage"].drop_duplicates().tolist()
            selected_beverages = st.multiselect(
                "Beverages for radar comparison",
                sorted(filtered["Beverage"].unique().tolist()),
                default=default_beverages,
                max_selections=5,
            )
            if selected_beverages:
                st.plotly_chart(radar_chart(filtered, selected_beverages), use_container_width=True)
            else:
                st.info("Choose at least one beverage to draw the radar chart.")

    with compare_tab:
        left, right = st.columns((1, 1))
        with left:
            st.plotly_chart(food_vs_drinks_chart(filtered, food), use_container_width=True)
        with right:
            top_food = food.nlargest(top_n, "Calories").sort_values("Calories")
            fig = px.bar(
                top_food,
                x="Calories",
                y="Food_Item",
                orientation="h",
                color_discrete_sequence=[PALETTE["accent"]],
                text="Calories",
                hover_data=["Fat_g", "Carb_g", "Fiber_g", "Protein_g"],
            )
            fig.update_traces(texttemplate="%{text:.0f}", textposition="outside", cliponaxis=False)
            fig.update_yaxes(title="")
            st.plotly_chart(apply_plot_style(fig, f"Top {top_n} foods by calories"), use_container_width=True)

        st.subheader("Secondary drinks nutrition file")
        st.dataframe(drinks_nutrition, use_container_width=True, hide_index=True)

    with data_tab:
        st.subheader("Filtered expanded drinks data")
        display_cols = [
            "Beverage_category",
            "Beverage",
            "Beverage_prep",
            "Calories",
            "Total Fat (g)",
            "Sugars (g)",
            "Protein (g)",
            "Caffeine (mg)",
        ]
        st.dataframe(filtered[display_cols], use_container_width=True, hide_index=True)
        st.download_button(
            "Download filtered drinks CSV",
            filtered.to_csv(index=False).encode("utf-8"),
            "filtered_starbucks_drinks.csv",
            "text/csv",
        )

        st.subheader("Food nutrition data")
        st.dataframe(food, use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
