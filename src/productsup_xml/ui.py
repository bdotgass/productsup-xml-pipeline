from tkinter import Tk, StringVar, OptionMenu, Button, filedialog

from productsup_xml.pipeline import run_pipeline
from productsup_xml.utils.xml_writer import ask_save_path, save_xml


TEMPLATES = [
    "Autocoupling",
    "Ringstand",
    "DryVertical",
    "DryHorizontal",
    "CR_StdPumps",
    "CR_Dim_Data",
    "CRE_StdPumps",
    "CRE_Dim_Data",
    "CRN_StdPumps",
    "CRN_Dim_Data",
    "CRIE_StdPumps",
    "CRIE_Dim_Data",
    "CRNE_StdPumps",
    "CRNE_Dim_Data",
    "TPE3_StdPumps",
    "TPE3_Dim_Data",
]


def launch_ui() -> None:
    window = Tk()
    window.title("Grundfos Express XML Converter")

    WIDTH, HEIGHT = 500, 100
    window.geometry(f"{WIDTH}x{HEIGHT}")

    csv_path = filedialog.askopenfilename(
        title="Select ProductsUP CSV",
        filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
    )

    menu_var = StringVar()
    menu_var.set("Select a template")

    dropdown = OptionMenu(window, menu_var, *TEMPLATES)
    dropdown.pack(pady=10)

    def on_run():
        product_type = menu_var.get()
        if product_type not in TEMPLATES or not csv_path:
            return
        xml_string = run_pipeline(product_type, csv_path)
        save_path = ask_save_path()
        save_xml(xml_string, save_path)

    Button(window, text="Run", command=on_run).pack(pady=10)

    window.mainloop()
