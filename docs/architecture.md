# **ProductsUP XML Pipeline — System Architecture**

This document describes the architecture of the **ProductsUP XML Generation Pipeline**, including module layout, data flow, parser design, and extensibility strategy. It provides a high‑level understanding of how the system transforms ProductsUP CSV exports into Firepond SPC XML.

---

## **1. High‑Level Architecture**

The system follows a **modular, layered architecture**:

```
┌──────────────────────────┐
│        UI Layer          │  → Tkinter interface (optional)
└───────────────┬──────────┘
                │
┌───────────────▼──────────┐
│     Pipeline Layer        │  → run_pipeline(), parser registry
└───────────────┬──────────┘
                │
┌───────────────▼──────────┐
│     Parser Layer          │  → One module per product family
└───────────────┬──────────┘
                │
┌───────────────▼──────────┐
│   Transformation Layer    │  → Data cleaning, joins, mapping rules
└───────────────┬──────────┘
                │
┌───────────────▼──────────┐
│     XML Builder Layer     │  → Instance + attribute generation
└───────────────────────────┘
```

Each layer has a single responsibility, making the system easy to maintain, test, and extend.

---

## **2. Directory Structure**

```
productsup_xml/
│
├── __init__.py              → Public API (run_pipeline, launch_ui)
├── pipeline.py              → Parser registry + pipeline entrypoint
├── ui.py                    → Tkinter UI
│
├── parsers/                 → All product-specific parsers
│   ├── __init__.py          → Exports all build_xml_* functions
│   ├── cr.py
│   ├── cre.py
│   ├── cre_dp.py
│   ├── crie.py
│   ├── crn.py
│   ├── crne.py
│   ├── tpe3.py
│   ├── dryhorizontal.py
│   ├── dryvertical.py
│   ├── ringstand.py
│   └── autocoupling.py
│
├── sample_data/
│   ├── sample_input.csv
│   └── sample_output.xml
│
└── tests/
    └── test_parsers.py
```

This structure separates concerns cleanly:

- **Top‑level package** exposes the public API  
- **Pipeline** orchestrates parser selection  
- **Parsers** contain transformation logic  
- **Tests** validate behavior  
- **Sample data** demonstrates usage  

---

## **3. Pipeline Architecture**

The pipeline is intentionally simple and predictable:

### **3.1 Parser Registry**

A dictionary maps product types to parser functions:

```python
PARSER_REGISTRY = {
    "CR_StdPumps": build_cr_stdpumps_xml,
    "CR_Dim_Data": build_cr_dimdata_xml,
    ...
}
```

This allows:

- Dynamic parser selection  
- Easy extension  
- Clear separation between pipeline and parser logic  

### **3.2 Pipeline Execution**

```python
def run_pipeline(product_type, csv_path):
    df = read_csv(...)
    parser = PARSER_REGISTRY[product_type]
    return parser(df)
```

The pipeline does not know anything about product‑specific rules.  
It simply delegates to the correct parser.

---

## **4. Parser Architecture**

Each parser module follows the same structure:

```
build_xml_stdpumps() or build_xml_dimdata()
    ↓
_filter_*()
    ↓
_prepare_*()
    ↓
_row_to_xml_*()
    ↓
_xml_header() + body + _xml_footer()
```

### **4.1 Public Entrypoints**

Each parser exposes one or two functions:

- `build_xml_stdpumps(df, pn_list_df)`
- `build_xml_dimdata(df, pn_list_df)`
- or simply `build_xml(df)` for SL/SE dimensional parsers

These are the only functions imported by the pipeline.

### **4.2 Internal Helpers**

Each parser contains:

- `_filter_*()` → row selection  
- `_prepare_*()` → data cleaning + transformation  
- `_row_to_xml_*()` → XML instance builder  
- `_xml_header()` / `_xml_footer()` → wrapper  

This pattern ensures:

- Consistency across all product families  
- Easy debugging  
- Easy onboarding for new contributors  

---

## **5. Data Flow**

### **5.1 Input**

- ProductsUP CSV export  
- Optional PN_Lists.xlsx sheet (for CR/CRE/CRIE/CRN/CRNE/TPE3)

### **5.2 Processing Steps**

1. **Filter rows**  
   Based on `Product_Type`, `Installation_Type`, etc.

2. **Join PN_Lists.xlsx**  
   Adds IDs and metadata not present in the CSV.

3. **Transform fields**  
   Examples:
   - Voltage extraction  
   - Lead time conversion  
   - Construction formatting  
   - Sensor mapping  
   - Flange mapping  
   - TPE3 size extraction  

4. **Generate XML**  
   Each row becomes an `<instance>` block.

5. **Wrap in Firepond SPC schema**

---

## **6. XML Generation Architecture**

All XML output follows the Firepond SPC structure:

```
<FirepondSPCDatabase>
  <instances>
    <class name="...">
      <instance name="...">
        <attribute name="..." value="..." type="..."/>
      </instance>
    </class>
  </instances>
</FirepondSPCDatabase>
```

### **Design Principles**

- No external XML libraries → predictable, readable output  
- Attribute order is deterministic  
- All values are string‑escaped where needed  
- Each parser controls its own attribute set  

---

## **7. Extensibility**

Adding a new product line requires:

1. Create a new parser module in `/parsers`
2. Implement:
   - `build_xml(...)`
   - `_filter_*()`
   - `_prepare_*()`
   - `_row_to_xml_*()`
3. Export it in `parsers/__init__.py`
4. Add it to `PARSER_REGISTRY`
5. Add tests in `tests/test_parsers.py`

This design makes the system **open for extension, closed for modification** (OCP).

---

## **8. Testing Architecture**

The test suite:

- Uses synthetic DataFrames (no external files)
- Tests every parser entrypoint
- Asserts:
  - Output is a string  
  - Output is non‑empty  
  - Output contains the correct `<class name="...">` tag  

This ensures:

- Fast tests  
- No reliance on real Grundfos data  
- High confidence in parser behavior  

---

## **9. UI Architecture**

The optional Tkinter UI:

- Allows non‑technical users to run the pipeline  
- Wraps `run_pipeline()`  
- Provides file selection and product type dropdown  
- Outputs XML to a file  

The UI is intentionally thin and does not contain business logic.

---

## **10. Design Goals**

The architecture is built around:

- **Modularity** — each parser is isolated  
- **Testability** — pure functions, no side effects  
- **Extensibility** — new product lines are easy to add  
- **Maintainability** — consistent structure across modules  
- **Safety** — no real data included in the repo  
- **Professionalism** — clean, readable, portfolio‑ready code  

