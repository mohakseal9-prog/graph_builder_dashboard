import streamlit as st


DEFAULT_COLOURS = ["#1F77B4", "#FF7F0E", "#2CA02C", "#9467BD", "#D62728"]


def run(df):
    st.subheader("Plot Data")

    numeric_columns = df.select_dtypes(include=["number"]).columns.tolist()
    if not numeric_columns:
        st.warning("This dataset has no numeric columns to use as Y-axis values.")
        return

    plot_type = st.selectbox(
        "Select Plot Type",
        ["Line Plot", "Bar Plot", "Scatter Plot"],
        key="plot_type",
    )

    # A multiselect is the way to add more lines/bars/point series to one chart.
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
        else:
            # Persist the latest submitted configuration through Streamlit reruns.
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

    # The first selected Y column uses the picker value; later ones use defaults.
    colours = [graph["first_colour"]] + DEFAULT_COLOURS
    colours = (colours * len(graph["y"]))[: len(graph["y"])]

    st.caption(
        f"X-axis: {graph['x']} | Y-axis series: {', '.join(graph['y'])}"
    )

    if graph["type"] == "Line Plot":
        st.line_chart(df, x=graph["x"], y=graph["y"], color=colours)
    elif graph["type"] == "Bar Plot":
        st.bar_chart(df, x=graph["x"], y=graph["y"], color=colours, stack=False)
    else:
        st.scatter_chart(df, x=graph["x"], y=graph["y"], color=colours, size=80)
