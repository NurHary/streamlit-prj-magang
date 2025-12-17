import streamlit as st

import pandas as pd


GC_DATA = pd.DataFrame(
    {
        "first": [0, 2, 4, 1, 4, 5],
        "second": [1, 2, 4, 5, 1, 5],
    }
)


def main():
    st.header("Uji Coba 1")
    st.write("Halo Dunia!")
    st.write("Halo Farhan!")
    st.bar_chart(GC_DATA)


if __name__ == "__main__":
    main()
