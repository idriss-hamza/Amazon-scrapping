import streamlit as st
import requests
import pandas as pd


API_URL = "http://127.0.0.1:8000" 

st.set_page_config(page_title="Amazon Deals Explorer", layout="wide")
st.title("Amazon Deals Explorer")

#Nav

st.sidebar.header("Filters")

category = st.sidebar.text_input("Category")
brand = st.sidebar.text_input("Brand")
min_price = st.sidebar.number_input("Min Price ($)", value=0.0)
max_price = st.sidebar.number_input("Max Price ($)", value=10000.0)
min_discount = st.sidebar.slider("Minimum Discount (%)", 0, 100, 0)
min_rating = st.sidebar.slider("Minimum Rating", 0.0, 5.0, 0.0)
sort_by = st.sidebar.selectbox("Sort by", ["price", "discount", "rating", "reviews"])
sort_order = st.sidebar.selectbox("Sort order", ["asc", "desc"])
page = st.sidebar.number_input("Page", min_value=1, value=1)
page_size = st.sidebar.number_input("Results per page", min_value=1, max_value=50, value=10)

# Buttons

if st.sidebar.button("Search Products"):
    params = {
        "category": category or None,
        "brand": brand or None,
        "min_price": min_price,
        "max_price": max_price,
        "min_discount": min_discount,
        "min_rating": min_rating,
        "sort_by": sort_by,
        "sort_order": sort_order,
        "page": page,
        "page_size": page_size
    }

    try:
        response = requests.get(f"{API_URL}/products", params=params)
        response.raise_for_status()
        data = response.json()

        if not data:
            st.warning("No products found with these filters.")
        else:
            df = pd.DataFrame(data)
            for _, row in df.iterrows():
                st.markdown("---")
                cols = st.columns([1,3])
                with cols[0]:
                    st.image(row["image"], width=150)
                with cols[1]:
                    st.markdown(f"### [{row['title']}]({row['product_link']})")
                    st.write(f"**Brand:** {row['brand']}")
                    st.write(f"**Category:** {row['category']}")
                    st.write(f"**Price:** ${row['price']} (Original: ${row['original_price']})")
                    st.write(f"**Discount:** {row['discount']}%")
                    st.write(f"**Rating:** {row['rating']} ({row['reviews']} reviews)")
                    st.write(f"**Availability:** {row['availability']}")
    except requests.exceptions.RequestException as e:
        st.error(f"Error fetching products: {e}")

if st.sidebar.button("Show Best Deals"):
    try:
        response = requests.get(f"{API_URL}/best-deals", params={"limit": 10})
        response.raise_for_status()
        data = response.json()
        st.header("Best Deals")
        for _, row in pd.DataFrame(data).iterrows():
            st.markdown("---")
            cols = st.columns([1,3])
            with cols[0]:
                st.image(row["image"], width=150)
            with cols[1]:
                st.markdown(f"### [{row['title']}]({row['product_link']})")
                st.write(f"**Brand:** {row['brand']}")
                st.write(f"**Price:** ${row['price']} (Original: ${row['original_price']})")
                st.write(f"**Discount:** {row['discount']}%")
                st.write(f"**Rating:** {row['rating']} ({row['reviews']} reviews)")
    except requests.exceptions.RequestException as e:
        st.error(f"Error fetching best deals: {e}")
