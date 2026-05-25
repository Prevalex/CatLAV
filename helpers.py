import csv
from alib import (read_llist_from_csv_file, save_llist_to_xlsx_file, read_pydata_from_json_file,
                  save_pydata_to_json_file,save_text_to_file, read_pydata_from_json_file)
from pprint import pprint, pformat

def add_symbol_to_lines(input_path, output_path, prefix='  [\"', suffix="\"],"):
    """
    Read input_path line-by-line, append 'symbol' to each line,
    and write to output_path line-by-line.
    """
    if not isinstance(input_path, str) or not isinstance(output_path, str):
        raise TypeError("input_path and output_path must be strings")

    try:
        # Use 'with' so files auto‑close even on errors
        with open(input_path, "r", encoding="utf-8") as infile, \
             open(output_path, "w", encoding="utf-8") as outfile:

            for line in infile:             # Efficient line-by-line reading [InlineCitation-1-Read a file line by line in Python - GeeksforGeeks](https://www.geeksforgeeks.org/python/read-a-file-line-by-line-in-python/)
                clean = line.rstrip("\n")   # Remove newline only
                outfile.write(prefix + clean + suffix + "\n")  # Write modified line [InlineCitation-2-Reading and Writing to text files in Python - GeeksforGeeks](https://www.geeksforgeeks.org/python/reading-writing-text-files-python/)

    except FileNotFoundError:
        print(f"Error: File not found: {input_path}")
    except PermissionError:
        print(f"Error: Permission denied when accessing files.")
    except Exception as e:
        # Catch-all so the program doesn't crash silently
        print(f"Unexpected error: {e}")



def read_csv(filename):
    try:
        with open(filename, mode='r', newline='', encoding='utf-8') as f:
            # Указываем стандартные параметры:
            # delimiter=","  — основной разделитель
            # quotechar='"'  — кавычки, защищающие внутри себя разделители
            reader = csv.reader(
                f,
                delimiter=',',
                quotechar='"',
                quoting=csv.QUOTE_MINIMAL
            )

            rows = []
            for row in reader:
                rows.append(row)
            return rows

    except FileNotFoundError:
        raise FileNotFoundError(f'Файл {filename} не найден')
    except csv.Error as e:
        raise RuntimeError(f'Ошибка CSV: {e}')
    except Exception as e:
        raise RuntimeError(f'Необработанная ошибка: {e}')


# Example usage:
if __name__ == "__main__":
    python_data = read_pydata_from_json_file('muk.grp.in.json')
    muk_grp_data = []
    top_grp = "KOD1"
    sub_grp = "KOD2"
    if isinstance(python_data, dict):
        if top_grp in python_data:
            if isinstance(python_data[top_grp], dict):
                for cat_grp_uid in python_data[top_grp]:
                    for sub_grp_uid in python_data[top_grp][cat_grp_uid][sub_grp]:
                        _chunk = [cat_grp_uid, python_data[top_grp][cat_grp_uid]["NAME"]]
                        if _chunk not in muk_grp_data:
                            muk_grp_data.append(_chunk)
                        _chunk = [cat_grp_uid, sub_grp_uid,
                                  python_data[top_grp][cat_grp_uid][sub_grp][sub_grp_uid]["NAME"]]
                        if _chunk not in muk_grp_data:
                            muk_grp_data.append(_chunk)
                # возвращаем 0 и кортеж значений для import
    save_pydata_to_json_file(muk_grp_data, "muk.grp.out.json")

    


    
    
