import pandas as pd
import numpy as np


# ============================================================
# PUBLIC ENTRYPOINT
# ============================================================

def build_xml(df: pd.DataFrame) -> str:
    """
    Build XML for Dry Horizontal installation products.
    """
    filtered = _filter_rows(df)
    prepared = _prepare_dataframe(filtered)
    body = "\n".join(prepared.apply(_row_to_xml, axis=1))
    return _xml_header() + body + _xml_footer()


# ============================================================
# FILTERING LOGIC
# ============================================================

def _filter_rows(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df = df[
        df["Installation_Type"].isin(
            ["Horizontal dry installation", "Dry installation"]
        )
    ]

    df = df[df["Product_Type"].isin(["SL1", "SLV", "SEV", "SE1", "SE2"])]

    df = df[(df["List_Price"] != 0) & (df["List_Price"].notnull())]

    return df


# ============================================================
# DATA PREPARATION
# ============================================================

def _prepare_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["First Three"] = df["Product_Description"].str[:-3]
    df["last"] = df["Product_Description"].str[-2:-1]

    df["nondupe"] = np.where(
        df["First Three"].duplicated(keep=False),
        df["First Three"] + "/" + df["last"],
        df["First Three"],
    )

    df.drop_duplicates(subset=["nondupe"], keep="first", inplace=True)

    df["Model_ID"] = np.where(
        df["First Three"].duplicated(keep=False),
        np.where(
            df["Poles"] == 2,
            df["First Three"] + "/" + df["last"],
            df["First Three"] + "/" + df["last"],
        ),
        df["First Three"],
    )

    df.fillna("", inplace=True)
    return df


# ============================================================
# XML ROW BUILDER
# ============================================================

def _row_to_xml(row) -> str:
    prodid = row["Product_Description"].replace(".", "_")
    prodid = "Dimensions_DryHoriz_" + prodid

    if prodid.endswith("_"):
        prodid = prodid[:-1]

    return f"""<instance name="{prodid}">
<class>
<ref name="ConTab_Dimensions_SL1_SLV"/>
</class>
<chartype value="doublebyte"/>
<attribute name="ModelID" value="{row['Model_ID']}" type="text"/>
<attribute name="Poles" value="{row['Poles']}" type="double"/>
<attribute name="ID" value="{prodid}" type="text"/>
<attribute name="D" value="{row['Dim_D']}" type="double"/>
<attribute name="F" value="{row['Dim_F']}" type="double"/>
<attribute name="Q1" value="{row['Dim_Q1']}" type="double"/>
<attribute name="Q2" value="{row['Dim_Q2']}" type="double"/>
<attribute name="Q3" value="{row['Dim_Q3']}" type="double"/>
<attribute name="Q4" value="{row['Dim_Q4']}" type="double"/>
<attribute name="Q5" value="{row['Dim_Q5']}" type="double"/>
<attribute name="Q6" value="{row['Dim_Q6']}" type="double"/>
<attribute name="Q8" value="{row['Dim_Q8']}" type="double"/>
<attribute name="Q10" value="{row['Dim_Q10']}" type="double"/>
<attribute name="QZ1" value="{row['Dim_QZ1']}" type="double"/>
<attribute name="QDc1" value="{row['Dim_QDC1']}" type="double"/>
<attribute name="QDN1" value="{row['Dim_QDN1']}" type="text"/>
<attribute name="Q01" value="{row['Dim_Q01']}" type="text"/>
<attribute name="D1N" value="{row['Dim_D1N']}" type="double"/>
<attribute name="D02" value="{row['Dim_D02']}" type="double"/>
<attribute name="D2N" value="{row['Dim_D2N']}" type="double"/>
<attribute name="Dc02" value="{row['Dim_DC02']}" type="double"/>
<attribute name="DN2" value="{row['Dim_DN2']}" type="text"/>
<attribute name="DT2" value="{row['Dim_DT2']}" type="double"/>
<attribute name="Q03" value="{row['Dim_Q03']}" type="double"/>
</instance>"""


# ============================================================
# XML WRAPPERS
# ============================================================

def _xml_header() -> str:
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<FirepondSPCDatabase version="3.0">
<controlnode/>
<models/>
<instances>
<class name="ConTab_Dimensions_SL1_SLV">
"""


def _xml_footer() -> str:
    return """
</class>
</instances>
</FirepondSPCDatabase>"""
