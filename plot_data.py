import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

DEFAULT_COLOURS = ["#1F77B4", "#FF7F0E", "#2CA02C", "#9467BD", "#D62728"]


def run(df):
    st.subheader("Plot Data")

    numeric_columns = df.select_dtypes(include=["number"]).columns.tolist()
    if not numeric_columns:
        st.warning("This dataset has no numeric columns to use as Y-axis values.")
        return
    if df.empty:
        st.warning("This dataset has no rows to plot.")
        return

    plot_type = st.selectbox(
        "Select Plot Type",
        [
            "Line Plot",
            "Bar Plot",
            "Scatter Plot",
            "Histogram",
            "Box Plot",
            "Violin Plot",
            "Area Plot",
            "Pie Chart",
            "Heatmap",
        ],
        key="plot_type",
    )

    with st.form("plot_data_form"):
        x_axis = st.selectbox(
            "Select X-axis column",
            options=df.columns.tolist(),
            key="plot_x_axis",
        )
        y_axes = st.multiselect(
            "Select Y-axis column(s)",
            options=numeric_columns,
            default=[numeric_columns[0]],
            key="plot_y_axes",
        )
        first_colour = st.color_picker(
            "Colour for the first Y-axis series",
            value="#FF4B4B",
            key="plot_first_colour",
        )
        draw_graph = st.form_submit_button("Draw / update graph")

    if draw_graph:
        if not y_axes:
            st.warning("Choose at least one Y-axis column.")
        elif x_axis in y_axes:
            st.warning("Choose a different column for the X-axis and Y-axis.")
        else:
            st.session_state["active_graph"] = {
                "type": plot_type,
                "x": x_axis,
                "y": y_axes,
                "first_colour": first_colour,
            }

    graph = st.session_state.get("active_graph")
    if not graph:
        st.info("Choose axes and click 'Draw / update graph'.")
        return

    if graph["x"] not in df.columns or any(column not in numeric_columns for column in graph["y"]):
        st.warning("The saved chart configuration does not match this dataset. Choose the axes again.")
        return
    if graph["x"] in graph["y"]:
        st.warning("Choose a different column for the X-axis and Y-axis.")
        return

    colours = [graph["first_colour"]] + DEFAULT_COLOURS
    colours = (colours * len(graph["y"]))[: len(graph["y"])]
    palette = dict(zip(graph["y"], colours))

    selected_data = df[[graph["x"], *graph["y"]]].dropna(subset=[graph["x"]])
    if selected_data.empty:
        st.warning("There are no rows with a value in the selected X-axis column.")
        return

    plot_data = selected_data.melt(
        id_vars=graph["x"],
        value_vars=graph["y"],
        var_name="Series",
        value_name="Value",
    ).dropna(subset=["Value"])
    if plot_data.empty:
        st.warning("There are no numeric values in the selected Y-axis columns.")
        return

    st.caption(f"X-axis: {graph['x']} | Y-axis series: {', '.join(graph['y'])}")
    fig, ax = plt.subplots(figsize=(10, 5))

    if graph["type"] == "Line Plot":
        sns.lineplot(
            data=plot_data,
            x=graph["x"],
            y="Value",
            hue="Series",
            hue_order=graph["y"],
            palette=palette,
            estimator=None,
            ax=ax,
        )
    elif graph["type"] == "Bar Plot":
        sns.barplot(
            data=plot_data,
            x=graph["x"],
            y="Value",
            hue="Series",
            hue_order=graph["y"],
            palette=palette,
            errorbar=None,
            ax=ax,
        )
    elif graph["type"] == "Scatter Plot":
        sns.scatterplot(
            data=plot_data,
            x=graph["x"],
            y="Value",
            hue="Series",
            hue_order=graph["y"],
            palette=palette,
            ax=ax,
        )
    elif graph["type"] == "Histogram":
        sns.histplot(
            data=plot_data,
            x="Value",
            hue="Series",
            hue_order=graph["y"],
            palette=palette,
            element="step",
            common_norm=False,
            ax=ax,
        )
        ax.set_xlabel("Value")
        ax.set_title("Distribution of selected Y-axis series (X-axis selection is not used)")
    elif graph["type"] == "Box Plot":
        box_plot_data = plot_data[:20]
        sns.swarmplot(
            data=box_plot_data,
            x=graph["x"],
            y="Value",
            hue="Series",
            hue_order=graph["y"],
            palette=palette,
            dodge=True,
            alpha=0.5,
            ax=ax,
        )
        sns.boxplot(
            data=box_plot_data,
            x=graph["x"],
            y="Value",
            hue="Series",
            hue_order=graph["y"],
            palette=palette,
            ax=ax,
        )
    elif graph["type"] == "Violin Plot":
        violin_plot_data = plot_data[:20]
        sns.swarmplot(
            data=violin_plot_data,
            x=graph["x"],
            y="Value",
            hue="Series",
            hue_order=graph["y"],
            palette=palette,
            dodge=True,
            alpha=0.5,
            ax=ax,
        )
        sns.violinplot(
            data=violin_plot_data,
            x=graph["x"],
            y="Value",
            hue="Series",
            hue_order=graph["y"],
            palette=palette,
            inner="point",
            cut=0,
            ax=ax,
        )
    elif graph["type"] == "Area Plot":
        area_data = selected_data.groupby(
            graph["x"], sort=False, dropna=True
        )[graph["y"]].mean().reset_index()
        x_is_ordered = (
            pd.api.types.is_numeric_dtype(area_data[graph["x"]])
            or pd.api.types.is_datetime64_any_dtype(area_data[graph["x"]])
        )
        if x_is_ordered:
            area_data = area_data.sort_values(graph["x"], kind="stable")
            x_values = area_data[graph["x"]].to_numpy()
        else:
            x_values = range(len(area_data))
            ax.set_xticks(list(x_values), area_data[graph["x"]].astype(str).tolist())

        for column, colour in zip(graph["y"], colours):
            ax.fill_between(
                x_values,
                area_data[column].to_numpy(),
                alpha=0.35,
                color=colour,
                label=column,
            )
        ax.legend(title="Series")
    elif graph["type"] == "Pie Chart":
        seaborn_color = sns.color_palette("Set2", n_colors=10)
        if len(graph["y"]) > 1:
            st.warning("Pie charts show one Y-axis series; using the first selected series.")
        if len(graph["y"][0]) > 10:
            st.warning("Pie charts with more than 10 slices may be hard to read so we will only display the first 10.")
        pie_data = selected_data.groupby(graph["x"], sort=False)[graph["y"][0]].sum()
        if (pie_data < 0).any() or pie_data.sum() <= 0:
            plt.close(fig)
            st.warning("Pie charts require non-negative values with a positive total.")
            return
        pie_data = pie_data[pie_data > 0]
        pie_use_data = pie_data[:10]
        ax.pie(
            pie_use_data,
            labels=pie_use_data.index.astype(str),
            colors=seaborn_color,
            autopct="%1.1f%%",
            explode=[0.05] * len(pie_use_data)
        )
        ax.set_title(f"{graph['y'][0]} by {graph['x']}")
    elif graph["type"] == "Heatmap":
        heatmap_data = selected_data.groupby(
            graph["x"], sort=False, dropna=True
        )[graph["y"]].mean()
        sns.heatmap(heatmap_data.T, cmap="YlGnBu", cbar_kws={"label": f"{graph['y']}"}, ax=ax)
        ax.set_xlabel(graph["x"])
        ax.set_ylabel("Y-axis series")
    else:
        plt.close(fig)
        st.warning(f"Unsupported plot type: {graph['type']}")
        return

    if graph["type"] not in ("Histogram", "Pie Chart", "Heatmap"):
        ax.set_xlabel(graph["x"])
        ax.set_ylabel("Value")
        ax.set_title(f"{graph['type']} by {graph['x']}")
    st.pyplot(fig, clear_figure=True)
    plt.close(fig)
