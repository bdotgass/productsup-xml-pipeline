# **Mapping Rules for ProductsUP XML Generation**

This document defines the transformation rules used by the **ProductsUP XML Pipeline**.  
It describes how CSV input data is interpreted, how product types map to specific parsers, and how each parser converts tabular data into structured XML.

The goal is to provide a clear, maintainable reference for contributors and reviewers.

---

## **1. Overview of the Pipeline**

The XML pipeline transforms **ProductsUP export CSV files** into **Firepond SPC XML**.  
Each product line (CR, CRE, CRIE, CRN, CRNE, TPE3, SL/SE, etc.) has its own parser module.

The pipeline:

1. Loads the CSV into a DataFrame  
2. Selects the correct parser based on `Product_Type` or user input  
3. Optionally merges PN_Lists.xlsx sheets  
4. Applies product‑specific transformation rules  
5. Generates XML instances wrapped in the Firepond SPC schema  

---

## **2. Parser Registry (Product Type → Parser Function)**

The pipeline uses a registry to map product types to parser entrypoints:

| Product Type / Category | Parser Function |
|-------------------------|-----------------|
| Autocoupling | `build_autocoupling_xml` |
| Dry Horizontal | `build_dryhorizontal_xml` |
| Dry Vertical | `build_dryvertical_xml` |
| Ring Stand | `build_ringstand_xml` |
| CR Standard Pumps | `build_cr_stdpumps_xml` |
| CR Dimensional Data | `build_cr_dimdata_xml` |
| CRE Standard Pumps | `build_cre_stdpumps_xml` |
| CRE Dimensional Data | `build_cre_dimdata_xml` |
| CRE‑DP Standard Pumps | `build_credp_stdpumps_xml` |
| CRE‑DP Dimensional Data | `build_credp_dimdata_xml` |
| CRIE Standard Pumps | `build_crie_stdpumps_xml` |
| CRIE Dimensional Data | `build_crie_dimdata_xml` |
| CRN Standard Pumps | `build_crn_stdpumps_xml` |
| CRN Dimensional Data | `build_crn_dimdata_xml` |
| CRNE Standard Pumps | `build_crne_stdpumps_xml` |
| CRNE Dimensional Data | `build_crne_dimdata_xml` |
| TPE3 Standard Pumps | `build_tpe3_stdpumps_xml` |
| TPE3 Dimensional Data | `build_tpe3_dimdata_xml` |

---

## **3. PN_Lists.xlsx Mapping Rules**

Some product lines require additional metadata not present in the ProductsUP export.  
These values are stored in **PN_Lists.xlsx**, with one sheet per product family.

Each sheet contains:

- `Product_Number` (join key)
- `StdPumps_ID` or `Dim_Data_ID`
- Additional attributes required for XML

### **Join Rules**

- Convert both sides to string  
- Perform an inner merge on `Product_Number`  
- Drop rows where the ID column is null  
- The ID column becomes the `<instance name="...">` value  

Example:

```
df["Product_Number"] = df["Product_Number"].astype(str)
pn["Product_Number"] = pn["Product_Number"].astype(str)
merged = df.merge(pn, on="Product_Number")
merged = merged[merged["StdPumps_ID"].notna()]
```

---

## **4. Shared Transformation Rules**

Across all parsers, the following conventions apply:

### **4.1 Voltage Extraction**
```
Rated_Voltage = "460x3 60Hz"
Voltage = Rated_Voltage.split("x")[1].split(" ")[0]
```

### **4.2 Lead Time Conversion**
```
Lead_Time (days) → Leadtime (weeks)
Leadtime = round(Lead_Time / 7) + " Weeks"
```

### **4.3 HP Normalization**
```
Power_hp = "5,0" → "5.0"
```

### **4.4 Construction**
```
Construction = Material + "/" + Impeller_Material
```

### **4.5 Family Extraction**
```
Family = Product_Description.split("-")[0]
```

---

## **5. SL/SE Dimensional Parsers (Dry Horizontal, Dry Vertical, Ring Stand)**

These parsers:

- Filter by `Installation_Type`
- Filter by `Product_Type` in `["SL1", "SLV", "SEV", "SE1", "SE2"]`
- Detect duplicate product descriptions
- Build a `Model_ID` using the first characters and pole count
- Generate XML with dimensional attributes (D, F, Q1, X1, Y1, etc.)

### **Duplicate Handling Rule**

If two products share the same base description:

```
First Three = Product_Description[:-3]
last = Product_Description[-2:-1]

Model_ID = First Three + "/" + last
```

---

## **6. CR / CRE / CRIE / CRN / CRNE Rules**

These product lines share common logic:

### **6.1 Supplier_ID / Model Formatting**
Examples:

- CR: `"CR 5-8-3ph"`
- CRE: `"CRE 10-6"`
- CRIE: `"CRIE 5-8"`
- CRN: `"CRN 10-4"`
- CRNE: `"CRNE 10-4"`

### **6.2 Flange Mapping**
```
G   → ANSI flange
B   → NPT Thread
FGJ → ANSI flange
BN  → NPT Thread
GJ  → ANSI flange
```

### **6.3 Pressure Sensor Mapping**
```
N → PS-Blank
Y → PS-Y
```

---

## **7. TPE3 Rules**

TPE3 has unique attributes:

### **7.1 Supplier_ID**
```
Supplier_ID = Product_Description.replace(" ", "_") + "_" + Phase + "_Phase"
```

### **7.2 SKB Attributes**
```
SKB_Pump_Material = "Mtl-Std_" + Material
SKB_Shaft_Seal = "Opt_Shaft_Seal_" + Seal_Type
SKB_Voltage = "Volts-" + Phase + "p_" + Rated_Voltage + "v"
```

### **7.3 TPE3 Size Extraction**
```
If Product_Description[5] == "D":
    TPE3_Size = Product_Description[7:9]
Else:
    TPE3_Size = Product_Description[5:7]
```

---

## **8. XML Output Structure**

All parsers output XML in the Firepond SPC format:

```xml
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<FirepondSPCDatabase version="3.0">
  <controlnode/>
  <models/>
  <instances>
    <class name="CLASS_NAME">
      <instance name="INSTANCE_ID">
        <class><ref name="CLASS_NAME"/></class>
        <chartype value="doublebyte"/>
        <attribute name="..." type="..." value="..."/>
      </instance>
    </class>
  </instances>
</FirepondSPCDatabase>
```

---

## **9. Error Handling Rules**

- If a product type is not in the registry → raise `ValueError`
- If PN_Lists.xlsx does not contain a matching Product_Number → row is skipped
- If required columns are missing → parser may raise `KeyError`
- All parsers expect a **cleaned DataFrame** (no NaN in critical fields)

---

## **10. Extending the System**

To add a new parser:

1. Create a new module in `/parsers`
2. Implement `build_xml(...)` or `build_xml_stdpumps(...)`
3. Add the function to `parsers/__init__.py`
4. Add an entry to `PARSER_REGISTRY` in `pipeline.py`
5. Add a test in `tests/test_parsers.py`
