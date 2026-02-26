import pandas as pd
import numpy as np


# ============================================================
# PUBLIC ENTRYPOINTS
# ============================================================

def build_xml_stdpumps(df: pd.DataFrame, pn_list_df: pd.DataFrame) -> str:
    """
    Build XML for TPE3 Standard Pumps.
    """
    filtered = _filter_stdpumps(df, pn_list_df)
    prepared = _prepare_stdpumps(filtered)
    body = "\n".join(prepared.apply(_row_to_xml_stdpumps, axis=1))
    return _xml_header_stdpumps() + body + _xml_footer()


def build_xml_dimdata(df: pd.DataFrame, pn_list_df: pd.DataFrame) -> str:
    """
    Build XML for TPE3 Dimensional Data.
    """
    filtered = _filter_dimdata(df, pn_list_df)
    prepared = _prepare_dimdata(filtered)
    body = "\n".join(prepared.apply(_row_to_xml_dimdata, axis=1))
    return _xml_header_dimdata() + body + _xml_footer()


# ============================================================
# FILTERING LOGIC
# ============================================================

def _filter_stdpumps(df: pd.DataFrame, pn_list_df: pd.DataFrame) -> pd.DataFrame:
    df = df[df["Product_Type"] == "TPE3"].copy()

    df["Product_Number"] = df["Product_Number"].astype(str)
    pn_list_df["Product_Number"] = pn_list_df["Product_Number"].astype(str)

    merged = pd.merge(df, pn_list_df, on="Product_Number")
    merged = merged[merged["StdPumps_ID"].notna()]
    return merged


def _filter_dimdata(df: pd.DataFrame, pn_list_df: pd.DataFrame) -> pd.DataFrame:
    df = df[df["Product_Type"] == "TPE3"].copy()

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
        df["Product_Description"].str.replace(" ", "_")
        + "_"
        + df["Phase"]
        + "_Phase"
    )

    df["HP"] = df["Power_hp"].astype(str).str.replace(",", ".", regex=False)

    df["SKB_Pump_Material"] = "Mtl-Std_" + df["Material"]
    df["SKB_Shaft_Seal"] = "Opt_Shaft_Seal_" + df["Seal_Type"]

    df["Lead_Time"] = (
        (df["Lead_Time"].astype(float) / 7)
        .round(1)
        .astype(str)
        + " Weeks"
    )

    df["TPE3_Size"] = np.where(
        df["Product_Description"].str[5] == "D",
        df["Product_Description"].str[7:9],
        df["Product_Description"].str[5:7],
    )

    df.fillna("", inplace=True)
    return df


def _prepare_dimdata(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["Supplier_ID"] = (
        df["Product_Description"].str.replace(" ", "_")
        + "_"
        + df["Phase"]
        + "_Phase"
    )

    df["HP"] = df["Power_hp"].astype(str).str.replace(",", ".", regex=False)

    df["SKB_Pump_Material"] = "Mtl-Std_" + df["Material"]
    df["SKB_Shaft_Seal"] = "Opt_Shaft_Seal_" + df["Seal_Type"]
    df["SKB_Voltage"] = (
        "Volts-" + df["Phase"] + "p_" + df["Rated_Voltage"] + "v"
    )

    df["TPE3_Size"] = np.where(
        df["Product_Description"].str[5] == "D",
        df["Product_Description"].str[7:9],
        df["Product_Description"].str[5:7],
    )

    df.fillna("", inplace=True)
    return df


# ============================================================
# XML ROW BUILDERS
# ============================================================

def _row_to_xml_stdpumps(row) -> str:
    return f"""<instance name="{row['StdPumps_ID']}">
<class>
<ref name="TPE3_StdPumps"/>
</class>
<chartype value="doublebyte"/>
<attribute name="SupplierID" type="text" value="{row['Supplier_ID']}"/>
<attribute name="PumpSize" type="text" value="{row['Product_Description']}"/>
<attribute name="ID" type="pointer" value="{row['StdPumps_ID']}"/>
<attribute name="HP" type="text" value="{row['HP']}"/>
<attribute name="Phase" type="text" value="{row['Phase']}"/>
<attribute name="Volts" type="text" value="{row['Rated_Voltage']}"/>
<attribute name="PumpMaterial" type="text" value="{row['Material']}"/>
<attribute name="SKBPumpMaterial" type="text" value="{row['SKB_Pump_Material']}"/>
<attribute name="Weight" type="text" value="{row['Gross_Weight_lb']}"/>
<attribute name="SealType" type="text" value="{row['Seal_Type']}"/>
<attribute name="SKBShaftSeal" type="text" value="{row['SKB_Shaft_Seal']}"/>
<attribute name="PartNumber" type="text" value="{row['Product_Number']}"/>
<attribute name="ListPrice" type="double" value="{row['List_Price']}"/>
<attribute name="Leadtime" type="text" value="{row['Lead_Time']}"/>
<attribute name="Suction" type="double" value="{row['Suction']}"/>
<attribute name="Discharge" type="double" value="{row['Discharge']}"/>
<attribute name="TPESize" type="text" value="{row['TPE3_Size']}"/>
<attribute name="ProductLine" type="text" value="{row['Product_Type']}"/>
<attribute name="MtrEnclosure" type="text" value="{row['Enclosure']}"/>
</instance>"""


def _row_to_xml_dimdata(row) -> str:
    return f"""<instance name="{row['Dim_Data_ID']}">
<class>
<ref name="ConTab_Dimensions_TPE3"/>
</class>
<chartype value="doublebyte"/>
<attribute name="PumpSize" type="text" value="{row['Product_Description']}"/>
<attribute name="PumpModel" type="text" value="{row['Supplier_ID']}"/>
<attribute name="SKBModel" type="text" value="{row['Product_Description']}"/>
<attribute name="ImageName" type="text" value="{row['Image_Name']}"/>
<attribute name="ID" type="pointer" value="{row['Dim_Data_ID']}"/>
<attribute name="HP" type="double" value="{row['HP']}"/>
<attribute name="Phase" type="double" value="{row['Phase']}"/>
<attribute name="Voltage" type="text" value="{row['Rated_Voltage']}"/>
<attribute name="PumpMaterial" type="text" value="{row['Material']}"/>
<attribute name="SKBPumpMaterial" type="text" value="{row['SKB_Pump_Material']}"/>
<attribute name="GrossWeight" type="double" value="{row['Gross_Weight_lb']}"/>
<attribute name="ShaftSeal" type="text" value="{row['Seal_Type']}"/>
<attribute name="SKBShaftSeal" type="text" value="{row['SKB_Shaft_Seal']}"/>
<attribute name="PumpPartNumber" type="text" value="{row['Product_Number']}"/>
<attribute name="MotorOnlyPartNumber" type="text" value="{row['MotorOnlyPartNumber']}"/>
<attribute name="SKBVoltage" type="text" value="{row['SKB_Voltage']}"/>
<attribute name="AC" type="double" value="{row['Dim_AC']}"/>
<attribute name="AD" type="double" value="{row['Dim_AD']}"/>
<attribute name="AE" type="double" value="{row['Dim_AE']}"/>
<attribute name="AF" type="double" value="{row['Dim_AF']}"/>
<attribute name="B1" type="double" value="{row['Dim_B1']}"/>
<attribute name="B2" type="double" value="{row['Dim_B2']}"/>
<attribute name="D1" type="double" value="{row['Dim_D1']}"/>
<attribute name="D2" type="double" value="{row['Dim_D2']}"/>
<attribute name="D3" type="double" value="{row['Dim_D3']}"/>
<attribute name="D4" type="double" value="{row['Dim_D4']}"/>
<attribute name="D5" type="double" value="{row['Dim_D5']}"/>
<attribute name="H1" type="double" value="{row['Dim_H1']}"/>
<attribute name="H2" type="double" value="{row['Dim_H2']}"/>
<attribute name="H3" type="double" value="{row['Dim_H3']}"/>
<attribute name="L1" type="double" value="{row['Dim_L1']}"/>
<attribute name="P" type="double" value="{row['Dim_P']}"/>
<attribute name="B3" type="double" value="{row['Dim_B3']}"/>
<attribute name="B4" type="double" value="{row['Dim_B4']}"/>
<attribute name="C1" type="double" value="{row['Dim_C1']}"/>
<attribute name="C5" type="double" value="{row['Dim_C5']}"/>
<attribute name="C6" type="double" value="{row['Dim_C6']}"/>
<attribute name="M" type="double" value="{row['Dim_M']}"/>
<attribute name="NetWeight" type="double" value="{row['Net_Weight_lb']}"/>
<attribute name="Suction" type="double" value="{row['Suction']}"/>
<attribute name="Discharge" type="double" value="{row['Discharge']}"/>
<attribute name="DimKey" type="text" value="{row['Dim_Key']}"/>
<attribute name="TPESize" type="text" value="{row['TPE3_Size']}"/>
<attribute name="ProductLine" type="text" value="{row['Product_Type']}"/>
<attribute name="Enclosure" type="text" value="{row['Enclosure']}"/>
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
<class name="TPE3_StdPumps">
"""


def _xml_header_dimdata() -> str:
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<FirepondSPCDatabase version="3.0">
<controlnode/>
<models/>
<instances>
<class name="ConTab_Dimensions_TPE3">
"""


def _xml_footer() -> str:
    return """
</class>
</instances>
</FirepondSPCDatabase>"""
