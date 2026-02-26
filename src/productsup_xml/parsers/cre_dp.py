import pandas as pd
import numpy as np


# ============================================================
# PUBLIC ENTRYPOINT
# ============================================================

def build_xml_stdpumps(df: pd.DataFrame, pn_list_df: pd.DataFrame) -> str:
    """
    Build XML for CRE-DP Standard Pumps.
    """
    filtered = _filter_stdpumps(df, pn_list_df)
    prepared = _prepare_stdpumps(filtered)
    body = "\n".join(prepared.apply(_row_to_xml_stdpumps, axis=1))
    return _xml_header_stdpumps() + body + _xml_footer()


# ============================================================
# FILTERING LOGIC
# ============================================================

def _filter_stdpumps(df: pd.DataFrame, pn_list_df: pd.DataFrame) -> pd.DataFrame:
    df = df[df["Product_Type"] == "CRE"].copy()

    df["Product_Number"] = df["Product_Number"].astype(str)
    pn_list_df["Product_Number"] = pn_list_df["Product_Number"].astype(str)

    merged = pd.merge(df, pn_list_df, on="Product_Number")
    merged = merged[merged["StdPumps_ID"].notna()]
    return merged


# ============================================================
# DATA PREPARATION
# ============================================================

def _prepare_stdpumps(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["Product_Line"] = "CRE-DP"

    df["Supplier_ID"] = (
        df["Product_Line"]
        + " "
        + df["Product_Description"].str[3:]
        + "_"
        + df["Rated_Voltage"].str.split("x").str[1].str.split(" ").str[0]
        + "V"
    )

    df["Model"] = df["Supplier_ID"]

    df["HP"] = (
        df["Power_hp"]
        .astype(str)
        .str.replace(",", ".", regex=False)
        .astype(float)
    )

    df["Voltage"] = df["Rated_Voltage"].str.split(" ").str[0]

    df["Family"] = (
        df["Product_Description"].str[:3]
        + "-DP"
        + df["Product_Description"].str.split("-").str[0].str[3:]
    )

    df["Construction"] = (
        df["Material"].astype(str)
        + "/"
        + df["Impeller_Material"].astype(str)
    )

    df["Leadtime"] = (
        (df["Lead_Time"].astype(float) / 7)
        .round(0)
        .astype(int)
        .astype(str)
        + " Weeks"
    )

    df.fillna("", inplace=True)
    return df


# ============================================================
# XML ROW BUILDER
# ============================================================

def _row_to_xml_stdpumps(row) -> str:
    return f"""<instance name="{row['StdPumps_ID']}">
<class>
<ref name="CRE_DP_StdPumps"/>
</class>
<chartype value="doublebyte"/>
<attribute name="ID" type="text" value="{row['StdPumps_ID']}"/>
<attribute name="ProductLine" type="text" value="{row['Product_Line']}"/>
<attribute name="SupplierID" type="text" value="{row['Supplier_ID']}"/>
<attribute name="Model" type="text" value="{row['Model']}"/>
<attribute name="HP" type="text" value="{row['HP']}"/>
<attribute name="Frame" type="text" value="{row['Frame']}"/>
<attribute name="SealType" type="text" value="{row['Seal_Type']}"/>
<attribute name="Phase" type="text" value="{row['Phase']}"/>
<attribute name="Voltage" type="text" value="{row['Voltage']}"/>
<attribute name="Weight" type="double" value="{row['Net_Weight_lb']}"/>
<attribute name="PartNumber" type="text" value="{row['Product_Number']}"/>
<attribute name="ListPrice" type="double" value="{row['List_Price']}"/>
<attribute name="Family" type="text" value="{row['Family']}"/>
<attribute name="Construction" type="text" value="{row['Construction']}"/>
<attribute name="Flanges" type="text" value="{row['Flange_Standard']}"/>
<attribute name="FlangeDim" type="text" value="{row['Flange_Dim']}"/>
<attribute name="FlangeRating" type="text" value="{row['Flange_Rating']}"/>
<attribute name="Enclosure" type="text" value="{row['Enclosure']}"/>
<attribute name="Leadtime" type="text" value="{row['Leadtime']}"/>
<attribute name="SensorRange" type="text" value="{row['Sensor_Range']}"/>
</instance>"""


# ============================================================
# XML WRAPPERS
# ============================================================

def _xml_header_stdpumps() -> str:
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<FirepondSPCDatabase version="3.0">
<controlnode/>
<models/>
<instances>
<class name="CRE_DP_StdPumps">
"""


def _xml_footer() -> str:
    return """
</class>
</instances>
</FirepondSPCDatabase>"""
