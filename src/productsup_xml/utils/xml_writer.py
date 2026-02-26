from tkinter import filedialog

def ask_save_path(default_ext: str = ".xml") -> str:
    return filedialog.asksaveasfilename(
        defaultextension=default_ext,
        filetypes=[("XML File", "*.xml")],
        title="Choose filename",
    )

def save_xml(xml_string: str, path: str) -> None:
    if not path:
        return
    with open(path, "w", encoding="utf-8") as f:
        f.write(xml_string)