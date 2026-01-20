import os

import pandas as pd
import plotly.express as px
import streamlit as st


def main() -> None:
    st.set_page_config(page_title="Aadhaar Dashboard", layout="wide")

    st.title("Aadhaar Dashboard")

    repo_root = os.path.dirname(os.path.abspath(__file__))

    default_totals_by_dataset = {
        "Enrolment": os.path.join(
            repo_root,
            "api_data_aadhar_enrolment",
            "api_data_aadhar_enrolment",
            "pincode_total_enrollment.csv",
        ),
        "Demographic": os.path.join(
            repo_root,
            "api_data_aadhar_demographic",
            "api_data_aadhar_demographic",
            "pincode_total_demographic.csv",
        ),
        "Biometric": os.path.join(
            repo_root,
            "api_data_aadhar_biometric",
            "api_data_aadhar_biometric",
            "pincode_total_biometric.csv",
        ),
    }
    default_pincode_latlon = os.path.join(repo_root, "India Pincode Locations_data.csv")

    st.sidebar.header("Data Files")
    dataset = st.sidebar.selectbox("Dataset", options=["Enrolment", "Demographic", "Biometric"])
    default_totals = default_totals_by_dataset[dataset]
    level = st.sidebar.selectbox("Map level", options=["State (no lat/lon needed)", "Pincode (requires lat/lon)"])

    if level == "State (no lat/lon needed)":
        totals_path = st.sidebar.text_input("Totals CSV path", value=default_totals)
        st.sidebar.caption(
            f"State map uses the {dataset.lower()} totals CSV and sums values by state. "
            "Expected columns: pincode, state, total_enrollment."
        )

        if not os.path.exists(totals_path):
            st.error(f"Totals file not found: {totals_path}")
            st.stop()

        totals = pd.read_csv(totals_path, dtype={"pincode": "string", "state": "string"})

        required_totals = {"state", "total_enrollment"}
        missing_totals = required_totals - set(totals.columns)
        if missing_totals:
            st.error(
                f"Totals CSV missing columns: {sorted(missing_totals)}. "
                "Re-run the dataset script to regenerate the totals with state included."
            )
            st.stop()

        totals["state"] = totals["state"].astype(str).str.strip()
        totals["total_enrollment"] = pd.to_numeric(totals["total_enrollment"], errors="coerce").fillna(0)

        state_totals = (
            totals.groupby("state", as_index=False)["total_enrollment"]
            .sum()
        )

        state_centroids = pd.DataFrame(
            [
                {"state": "Andhra Pradesh", "latitude": 15.9129, "longitude": 79.74},
                {"state": "Arunachal Pradesh", "latitude": 28.218, "longitude": 94.7278},
                {"state": "Assam", "latitude": 26.2006, "longitude": 92.9376},
                {"state": "Bihar", "latitude": 25.0961, "longitude": 85.3131},
                {"state": "Chhattisgarh", "latitude": 21.2787, "longitude": 81.8661},
                {"state": "Goa", "latitude": 15.2993, "longitude": 74.124},
                {"state": "Gujarat", "latitude": 22.2587, "longitude": 71.1924},
                {"state": "Haryana", "latitude": 29.0588, "longitude": 76.0856},
                {"state": "Himachal Pradesh", "latitude": 31.1048, "longitude": 77.1734},
                {"state": "Jharkhand", "latitude": 23.6102, "longitude": 85.2799},
                {"state": "Karnataka", "latitude": 15.3173, "longitude": 75.7139},
                {"state": "Kerala", "latitude": 10.8505, "longitude": 76.2711},
                {"state": "Madhya Pradesh", "latitude": 22.9734, "longitude": 78.6569},
                {"state": "Maharashtra", "latitude": 19.7515, "longitude": 75.7139},
                {"state": "Manipur", "latitude": 24.6637, "longitude": 93.9063},
                {"state": "Meghalaya", "latitude": 25.467, "longitude": 91.3662},
                {"state": "Mizoram", "latitude": 23.1645, "longitude": 92.9376},
                {"state": "Nagaland", "latitude": 26.1584, "longitude": 94.5624},
                {"state": "Odisha", "latitude": 20.9517, "longitude": 85.0985},
                {"state": "Punjab", "latitude": 31.1471, "longitude": 75.3412},
                {"state": "Rajasthan", "latitude": 27.0238, "longitude": 74.2179},
                {"state": "Sikkim", "latitude": 27.533, "longitude": 88.5122},
                {"state": "Tamil Nadu", "latitude": 11.1271, "longitude": 78.6569},
                {"state": "Telangana", "latitude": 18.1124, "longitude": 79.0193},
                {"state": "Tripura", "latitude": 23.9408, "longitude": 91.9882},
                {"state": "Uttar Pradesh", "latitude": 26.8467, "longitude": 80.9462},
                {"state": "Uttarakhand", "latitude": 30.0668, "longitude": 79.0193},
                {"state": "West Bengal", "latitude": 22.9868, "longitude": 87.855},
                {"state": "Delhi", "latitude": 28.7041, "longitude": 77.1025},
                {"state": "Jammu and Kashmir", "latitude": 33.7782, "longitude": 76.5762},
                {"state": "Ladakh", "latitude": 34.1526, "longitude": 77.5771},
                {"state": "Puducherry", "latitude": 11.9416, "longitude": 79.8083},
                {"state": "Chandigarh", "latitude": 30.7333, "longitude": 76.7794},
                {"state": "Andaman and Nicobar Islands", "latitude": 11.7401, "longitude": 92.6586},
                {"state": "Lakshadweep", "latitude": 10.5667, "longitude": 72.6417},
                {"state": "Dadra and Nagar Haveli and Daman and Diu", "latitude": 20.1809, "longitude": 73.0169},
            ]
        )

        state_totals["state_norm"] = state_totals["state"].astype(str).str.strip()
        state_centroids["state_norm"] = state_centroids["state"].astype(str).str.strip()

        merged = state_totals.merge(
            state_centroids[["state_norm", "latitude", "longitude"]],
            on="state_norm",
            how="left",
        )

        unmatched = merged[merged["latitude"].isna()]["state"].dropna().unique().tolist()
        if unmatched:
            st.warning(
                "Some states/UTs could not be placed on the map (no centroid match): "
                + ", ".join(sorted(unmatched))
            )

        merged = merged.dropna(subset=["latitude", "longitude"])

        st.sidebar.header("Filters")
        min_v = int(merged["total_enrollment"].min())
        max_v = int(merged["total_enrollment"].max())
        selected_range = st.sidebar.slider(
            "Total count range",
            min_value=min_v,
            max_value=max_v,
            value=(min_v, max_v),
        )
        merged = merged[
            (merged["total_enrollment"] >= selected_range[0])
            & (merged["total_enrollment"] <= selected_range[1])
        ]

        st.caption(
            f"Showing {len(merged):,} states/UTs. "
            f"Range: {selected_range[0]:,} to {selected_range[1]:,}."
        )

        fig = px.scatter_geo(
            merged,
            lat="latitude",
            lon="longitude",
            color="total_enrollment",
            size="total_enrollment",
            size_max=45,
            hover_name="state",
            hover_data={"total_enrollment": ":,"},
            color_continuous_scale="Turbo",
            projection="mercator",
            height=700,
        )
        fig.update_geos(
            center={"lat": 22.5, "lon": 79.0},
            lataxis_range=[6, 38],
            lonaxis_range=[68, 98],
            visible=False,
        )
        fig.update_layout(margin={"r": 0, "t": 0, "l": 0, "b": 0})
        st.plotly_chart(fig, width="stretch")

        with st.expander("Preview state totals"):
            st.dataframe(merged[["state", "total_enrollment"]].sort_values("total_enrollment", ascending=False))

    else:
        totals_path = st.sidebar.text_input("Totals CSV path", value=default_totals)
        latlon_path = default_pincode_latlon

        st.sidebar.caption(
            f"Pincode map uses the {dataset.lower()} totals CSV and fixed root lat/lon file: `India Pincode Locations_data.csv`."
        )

        if not os.path.exists(totals_path):
            st.error(f"Totals file not found: {totals_path}")
            st.stop()

        if not os.path.exists(latlon_path):
            st.warning(
                f"Lat/Lon file not found: {latlon_path}\n\n"
                "Please place `India Pincode Locations_data.csv` at the repo root."
            )
            st.stop()

        totals = pd.read_csv(totals_path, dtype={"pincode": "string"})
        latlon_raw = pd.read_csv(latlon_path, dtype={"Pincode": "string"}, low_memory=False)

        required_totals = {"pincode", "total_enrollment"}
        missing_totals = required_totals - set(totals.columns)
        if missing_totals:
            st.error(f"Totals CSV missing columns: {sorted(missing_totals)}")
            st.stop()

        required_latlon = {"Pincode", "Latitude", "Longitude"}
        missing_latlon = required_latlon - set(latlon_raw.columns)
        if missing_latlon:
            st.error(
                f"Lat/Lon CSV missing columns: {sorted(missing_latlon)}. "
                "Expected columns: Pincode, Latitude, Longitude."
            )
            st.stop()

        extra_cols = [c for c in ["Place Name"] if c in latlon_raw.columns]
        latlon = latlon_raw[["Pincode", "Latitude", "Longitude", *extra_cols]].copy()
        latlon = latlon.rename(
            columns={
                "Pincode": "pincode",
                "Latitude": "latitude",
                "Longitude": "longitude",
                "Place Name": "place_name",
            }
        )

        totals["pincode"] = totals["pincode"].astype(str).str.strip()
        totals["total_enrollment"] = pd.to_numeric(totals["total_enrollment"], errors="coerce").fillna(0)

        if "state" in totals.columns:
            totals["state"] = totals["state"].astype(str).str.strip()

        latlon["pincode"] = latlon["pincode"].astype(str).str.strip()
        latlon["latitude"] = pd.to_numeric(latlon["latitude"], errors="coerce")
        latlon["longitude"] = pd.to_numeric(latlon["longitude"], errors="coerce")
        latlon = latlon.dropna(subset=["latitude", "longitude"])

        latlon = (
            latlon.groupby("pincode", as_index=False)
            .agg(
                {
                    "latitude": "mean",
                    "longitude": "mean",
                    **({"place_name": "first"} if "place_name" in latlon.columns else {}),
                }
            )
        )

        df = totals.merge(latlon, on="pincode", how="inner")

        df = df.dropna(subset=["latitude", "longitude"])

        if df.empty:
            st.error("After joining totals with lat/lon, no rows remain. Check pincode formats and data.")
            st.stop()

        st.sidebar.header("Filters")
        min_v = int(df["total_enrollment"].min())
        max_v = int(df["total_enrollment"].max())

        selected_range = st.sidebar.slider(
            "Total count range",
            min_value=min_v,
            max_value=max_v,
            value=(min_v, max_v),
        )

        df = df[
            (df["total_enrollment"] >= selected_range[0])
            & (df["total_enrollment"] <= selected_range[1])
        ]

        st.caption(
            f"Showing {len(df):,} pincodes. "
            f"Range: {selected_range[0]:,} to {selected_range[1]:,}."
        )

        if "state" not in df.columns:
            df["state"] = ""
        if "place_name" not in df.columns:
            df["place_name"] = ""

        fig = px.scatter_map(
            df,
            lat="latitude",
            lon="longitude",
            color="total_enrollment",
            size="total_enrollment",
            size_max=18,
            zoom=3.4,
            center={"lat": 22.5, "lon": 79.0},
            hover_name="pincode",
            hover_data={
                "latitude": False,
                "longitude": False,
            },
            custom_data=["total_enrollment", "place_name", "state"],
            color_continuous_scale="Turbo",
            height=700,
        )

        fig.update_traces(
            hovertemplate=(
                "<b>Pincode</b>: %{hovertext}<br>"
                "<b>Total enrollment</b>: %{customdata[0]:,}<br>"
                "<b>Place</b>: %{customdata[1]}<br>"
                "<b>State</b>: %{customdata[2]}<br>"
                "<extra></extra>"
            )
        )

        fig.update_layout(
            margin={"r": 0, "t": 0, "l": 0, "b": 0},
        )

        st.plotly_chart(fig, width="stretch")

        with st.expander("Preview joined data"):
            st.dataframe(
                df[["pincode", "total_enrollment", "latitude", "longitude"]].sort_values(
                    "total_enrollment", ascending=False
                )
            )


if __name__ == "__main__":
    main()
