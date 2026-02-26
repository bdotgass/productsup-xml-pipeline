import pandas as pd
import numpy as np
import re


# ============================================================
# PUBLIC ENTRYPOINTS
# ============================================================

def build_xml_stdpumps(df: pd.DataFrame, pn_list_df: pd.DataFrame) -> str:
    """
    Build XML for CRNE Standard Pumps.
    """
    filtered = _filter_stdpumps(df, pn_list_df)
    prepared = _prepare_stdpumps(filtered)
    body = "\n".join(prepared.apply(_row_to_xml_stdpumps, axis=1))
    return _xml_header_stdpumps() + body + _xml_footer()


def build_xml_dimdata(df: pd.DataFrame, pn_list_df: pd.DataFrame) -> str:
    """
    Build XML for CRNE Dimensional Data.
    """
    filtered = _filter_dimdata(df, pn_list_df)
    prepared = _prepare_dimdata(filtered)
    body = "\n".join(prepared.apply(_row_to_xml_dimdata, axis=1))
    xml = _xml_header_dimdata() + body + _xml_footer()

    # Escape stray ampersands
    regex = re.compile(r"&(?!amp;|lt;|gt;)")
    return regex.sub("&amp;", xml)


# ============================================================
# FILTERING LOGIC
# ============================================================

def _filter_stdpumps(df: pd.DataFrame, pn_list_df: pd.DataFrame) -> pd.DataFrame:
    df = df[df["Product_Type"] == "CRNE"].copy()

    df["Product_Number"] = df["Product_Number"].astype(str)
    pn_list_df["Product_Number"] = pn_list_df["Product_Number"].astype(str)

    merged = pd.merge(df, pn_list_df, on="Product_Number")
    merged = merged[merged["StdPumps_ID"].notna()]
    return merged


def _filter_dimdata(df: pd.DataFrame, pn_list_df: pd.DataFrame) -> pd.DataFrame:
    df = df[df["Product_Type"] == "CRNE"].copy()

    df["Product_Number"] = df["Product_Number"].astype(str)
    pn_list_df["Product_Number"] = pn_list_df["Product_Number"].astype(str)

    merged = pd.merge(df, pn_list_df, on="Product_Number")
    merged = merged[merged["Dim_Data_ID"].notna()]
    return merged


# ============================================================
# DATA PREPARATION
# ============================================================

def _prepare_stdpumps(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["Supplier_ID"] = (
        df["Product_Description"].str[:4]
        + " "
        + df["Product_Description"].str[4:]
    )

    df["Model"] = df["Supplier_ID"]

    df["MechGRP_PumpModel"] = (
        df["Product_Description"].str[:2]
        + df["Product_Description"].str[4:6].str.replace("-", "")
    )

    df["HP"] = (
        df["Power_hp"]
        .astype(str)
        .str.replace(",", ".", regex=False)
    )

    df["Voltage"] = (
        df["Rated_Voltage"].str.split("x").str[1].str.split(" ").str[0]
    )

    df["Family"] = df["Product_Description"].str.split("-").str[0]

    df["Construction"] = df["Material"] + "/" + df["Impeller_Material"]

    df["Lead_Time"] = (
        (df["Lead_Time"].astype(float) / 7)
        .round(1)
        .astype(str)
        + " Weeks"
    )

    df["Pressure_Sensor"] = df["Pressure_Sensor"].map(
        {"N": "PS-Blank", "Y": "PS-Y"}
    )

    df.fillna("", inplace=True)
    return df


def _prepare_dimdata(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["Supplier_ID"] = (
        df["Product_Description"].str[:4]
        + " "
        + df["Product_Description"].str[4:]
    )

    df["Model"] = df["Supplier_ID"]

    df["HP"] = (
        df["Power_hp"]
        .astype(str)
        .str.replace(",", ".", regex=False)
    )

    df["Voltage"] = (
        df["Rated_Voltage"].str.split("x").str[1].str.split(" ").str[0]
    )

    df["Family"] = df["Product_Description"].str.split("-").str[0]

    df["Construction"] = df["Material"] + "/" + df["Impeller_Material"]

    df["Lead_Time"] = (
        (df["Lead_Time"].astype(float) / 7)
        .round(1)
        .astype(str)
        + " Weeks"
    )

    df["Pressure_Sensor"] = df["Pressure_Sensor"].map(
        {"N": "PS-Blank", "Y": "PS-Y"}
    )

    df["CAD"] = df["CAD"].astype(str)

    df.fillna("", inplace=True)
    return df


# ============================================================
# XML ROW BUILDERS
# ============================================================

def _row_to_xml_stdpumps(row) -> str:
    return f"""<instance name="{row['StdPumps_ID']}">
<class>
<ref name="CRNE_StdPumps"/>
</class>
<chartype value="doublebyte"/>
<attribute name="ID" type="pointer" value="{row['StdPumps_ID']}"/>
<attribute name="ProductLine" type="text" value="{row['Product_Type']}"/>
<attribute name="SupplierID" type="text" value="{row['Supplier_ID']}"/>
<attribute name="Model" type="text" value="{row['Model']}"/>
<attribute name="Stages" type="text" value="{row['Stages']}"/>
<attribute name="MechGRP_PumpModel" type="text" value="{row['MechGRP_PumpModel']}"/>
<attribute name="HP" type="text" value="{row['HP']}"/>
<attribute name="Frame" type="text" value="{row['Frame']}"/>
<attribute name="SealType" type="text" value="{row['Seal_Type']}"/>
<attribute name="Phase" type="text" value="{row['Phase']}"/>
<attribute name="Voltage" type="text" value="{row['Voltage']}"/>
<attribute name="Weight" type="double" value="{row['Gross_Weight_lb']}"/>
<attribute name="PartNumber" type="text" value="{row['Product_Number']}"/>
<attribute name="ListPrice" type="double" value="{row['List_Price']}"/>
<attribute name="Family" type="text" value="{row['Family']}"/>
<attribute name="Construction" type="text" value="{row['Construction']}"/>
<attribute name="Flanges" type="text" value="{row['Flanges']}"/>
<attribute name="FlangeDim" type="text" value="{row['Flange_Dim']}"/>
<attribute name="FlangeRating" type="text" value="{row['Flange_Rating']}"/>
<attribute name="MtrEnclosure" type="text" value="{row['Enclosure']}"/>
<attribute name="Leadtime" type="text" value="{row['Lead_Time']}"/>
<attribute name="SensorRange" type="text" value="{row['Sensor_Range']}"/>
<attribute name="WithSensor" type="text" value="{row['Pressure_Sensor']}"/>
</instance>"""


def _row_to_xml_dimdata(row) -> str:
    return f"""<instance name="{row['Dim_Data_ID']}">
<class>
<ref name="ConTab_Dimensions_CRNE"/>
</class>
<chartype value="doublebyte"/>
<attribute name="ID" type="pointer" value="{row['Dim_Data_ID']}"/>
<attribute name="ProductLine" type="text" value="{row['Product_Type']}"/>
<attribute name="SupplierID" type="text" value="{row['Supplier_ID']}"/>
<attribute name="Model" type="text" value="{row['Model']}"/>
<attribute name="HP" type="text" value="{row['HP']}"/>
<attribute name="Frame" type="text" value="{row['Frame']}"/>
<attribute name="SealType" type="text" value="{row['Seal_Type']}"/>
<attribute name="Phase" type="text" value="{row['Phase']}"/>
<attribute name="Voltage" type="text" value="{row['Voltage']}"/>
<attribute name="Weight" type="double" value="{row['Gross_Weight_lb']}"/>
<attribute name="PartNumber" type="text" value="{row['Product_Number']}"/>
<attribute name="Family" type="text" value="{row['Family']}"/>
<attribute name="Construction" type="text" value="{row['Construction']}"/>
<attribute name="Flanges" type="text" value="{row['Flanges']}"/>
<attribute name="FlangeDim" type="text" value="{row['Flange_Dim']}"/>
<attribute name="FlangeRating" type="text" value="{row['Flange_Rating']}"/>
<attribute name="MtrEnclosure" type="text" value="{row['Enclosure']}"/>
<attribute name="SensorRange" type="text" value="{row['Sensor_Range']}"/>
<attribute name="WithSensor" type="text" value="{row['Pressure_Sensor']}"/>
<attribute name="B1" type="double" value="{row['Dim_B1']}"/>
<attribute name="D1" type="double" value="{row['Dim_D1']}"/>
<attribute name="D2" type="double" value="{row['Dim_D2']}"/>
<attribute name="D3" type="double" value="{row['Dim_D3']}"/>
<attribute name="B1_B2" type="double" value="{row['Dim_B1_B2']}"/>
<attribute name="B2" type="double" value="{row['Dim_B2']}"/>
<attribute name="DrawingKey" type="text" value="{row['Drawing_Key']}"/>
<attribute name="BrochureURL" type="text" value="{row['Brochure_URL']}"/>
<attribute name="IOM_URL" type="text" value="{row['IOM_URL']}"/>
<attribute name="CAD" type="text" value="{row['CAD']}"/>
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
<class name="CRNE_StdPumps">
"""


def _xml_header_dimdata() -> str:
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<FirepondSPCDatabase version="3.0">
<controlnode/>
<models/>
<instances>
<class name="ConTab_Dimensions_CRNE">
"""


def _xml_footer() -> str:
    return """
</class>
</instances>
</FirepondSPCDatabase>"""
