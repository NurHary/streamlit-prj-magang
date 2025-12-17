import pandas as pd

GC_DATAFRAME = pd.read_csv("data.csv")
UNUSED_DATA = [
    "NOMOR PPK",  # Unusable
    "NO PRANOTA",  # unusable
    "NAMA JASA",  # All "Dermaga"
    "TERMINAL",
]  # Unused Data


def print_data():
    print("============== Empty ========================")
    cleared_data = GC_DATAFRAME
    for i in UNUSED_DATA:
        cleared_data = cleared_data.drop(i, axis=1)

    print(cleared_data)

    # Outlier
    print("============== Outlier ========================")
    jum_prod = cleared_data["JUMLAH PRODUKSI"]
    jum_prod = jum_prod.astype(float)

    dq1 = jum_prod.quantile(0.25)
    dq3 = jum_prod.quantile(0.75)
    iqr = dq3 - dq1
    qmin = dq1 - 1.5 * iqr
    qma = dq3 + 1.5 * iqr

    # Drop Outlier
    outliner = jum_prod[(jum_prod < qmin) | (jum_prod > qma)]
    for i in outliner.index.values.tolist():  # Ignore
        cleared_data = cleared_data.drop(i, axis=0)
    cleared_data = cleared_data.reset_index()
    print(cleared_data)


if __name__ == "__main__":
    print_data()
