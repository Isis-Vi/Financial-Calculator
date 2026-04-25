from expense import Expense
import calendar
import datetime
import json
import os

CONFIG_FILE = "config.json"
# ---------------- CONFIG ----------------

def load_config():
    if not os.path.exists(CONFIG_FILE):
        return {}
    with open(CONFIG_FILE, "r") as f:
        return json.load(f)

def save_config(config):
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=4)

def reset_all_data():
    confirm = input(red("Reset total. ¿Seguro? (s/n): ")).lower()
    if confirm != "s":
        return

    config = {
        "presupuesto": 0,
        "categorias": [
            "Comida",
            "Vivienda",
            "Transporte",
            "Diversion",
            "Varios"
        ]
    }

    save_config(config)

    with open("expenses.csv", "w") as f:
        pass

    print(green("Sistema reiniciado."))

def get_budget():
    config = load_config()

    if "presupuesto" not in config:
        print(blue("No hay presupuesto configurado."))
        presupuesto = float(input(yellow("Ingresa tu presupuesto mensual: ")))
        config["presupuesto"] = presupuesto
        save_config(config)
    else:
        presupuesto = config["presupuesto"]

    return presupuesto

def update_budget():
    config = load_config()
    nuevo = float(input("Nuevo presupuesto: "))
    config["presupuesto"] = nuevo
    save_config(config)
    print(green("Presupuesto actualizado."))

def get_categories():
    config = load_config()
    return config.get("categorias", [
        "Comida/Mercado",
        "Hogar",
        "Trabajo",
        "Ocio/Diversion",
        "Otros/Varios"
    ])

def add_category():
    config = load_config()
    nueva = input(yellow("Nueva categoría: ")).strip()

    if "categorias" not in config:
        config["categorias"] = []

    if nueva in config["categorias"]:
        print(red("Esa categoría ya existe."))
        return
    
    if nueva != " ":
        config["categorias"].append(nueva)
        save_config(config)
        print(green("Categoría agregada."))

def show_categories():
    categorias = get_categories()

    if not categorias:
        print(blue("No hay categorías configuradas."))
        return

    print(green("Categorías actuales:"))
    for i, cat in enumerate(categorias, 1):
        print(f"{i}. {cat}")

# ---------------- INPUT ----------------

def safe_float_input(msg):
    while True:
        try:
            return float(input(msg))
        except ValueError:
            print(red("Ingresa un número válido."))

def get_user_expense():
    print(blue("Ingresa la información del gasto que deseas registrar."))
    expense_name = input("\nNombre del gasto: ")
    expense_amount = safe_float_input("Valor del gasto: ")

    fecha = datetime.datetime.now().strftime("%Y-%m-%d")

    expense_categories = get_categories()

    while True:
        print(yellow("\nIngrese el número correspondiente a la categoría:"))
        for i, category_name in enumerate(expense_categories):
            print(f"{i + 1}. {category_name}")

        try:
            selected_index = int(input(green("Número de categoría: "))) - 1
            if selected_index in range(len(expense_categories)):
                selected_category = expense_categories[selected_index]
                return Expense(
                    name=expense_name,
                    category=selected_category,
                    amount=expense_amount,
                    date=fecha 
                    )
        except ValueError:
            pass

        print("Valor inválido. Intenta de nuevo.")

# ---------------- FILE ----------------

def save_expense_to_file(expense: Expense, expense_file_path):
    with open(expense_file_path, "a") as f:
        f.write(f"{expense.name},{expense.amount},{expense.category},{expense.date}\n")

# ---------------- LOGIC ----------------

def summarize_expenses(expense_file_path, presupuesto):
    print(green("RESUMEN DE GASTOS"))

    expenses = []

    if not os.path.exists(expense_file_path):
        print(yellow("No hay gastos registrados aún."))
        return

    with open(expense_file_path, "r") as f:
        for line in f:
            name, amount, category, date = line.strip().split(",")
            expenses.append(
                Expense(name=name, amount=float(amount), category=category, date=date))

    amount_by_category = {}
    for expense in expenses:
        amount_by_category[expense.category] = amount_by_category.get(expense.category, 0) + expense.amount

    print(yellow("\nGastos por categoría:"))
    for key, amount in amount_by_category.items():
        print(f"{key}: ${amount:.2f}")

    total_spent = sum(x.amount for x in expenses)
    print(yellow(f"\nGasto total: ${total_spent:.2f}"))

    remaining = presupuesto - total_spent
    print(f"Presupuesto restante: ${remaining:.2f}")

    now = datetime.datetime.now()
    days_in_month = calendar.monthrange(now.year, now.month)[1]
    remaining_days = days_in_month - now.day

    if remaining_days > 0:
        daily = remaining / remaining_days
        print(green(f"Presupuesto diario disponible: ${daily:.2f}"))


# ---------------- UI ----------------

def green(text):
    return f"\033[92m{text}\033[0m"

def red(text):
    return f"\033[91m{text}\033[0m"

def blue(text):
    return f"\033[94m{text}\033[0m"

def yellow(text):
    return f"\033[93m{text}\033[0m"


def main():
    print(green(f" ¡ CALCULADURA FINANCIERA !"))
    expense_file_path = "expenses.csv"

    while True:
        print(blue("\n----- MENÚ ------"))
        print("1. Ver presupuesto")
        print("2. Cambiar presupuesto")
        print("3. Agregar gasto")
        print("4. Ver resumen")
        print("5. Agregar categoría")
        print("6. Ver categorías")
        print(red("8. Resetear todos los datos"))
        print("9. Salir")
        print("------------------\n")

        opcion = input(green("digita el número correspondiente a una opción: "))
        print("\n------------------\n")

        if opcion == "1":
            presupuesto = get_budget()
            print(green(f"Presupuesto actual: ${presupuesto}"))

        elif opcion == "2":
            update_budget()

        elif opcion == "3":
            expense = get_user_expense()
            save_expense_to_file(expense, expense_file_path)

        elif opcion == "4":
            presupuesto = get_budget()
            summarize_expenses(expense_file_path, presupuesto)

        elif opcion == "5":
            add_category()

        elif opcion == "6":
            show_categories()

        elif opcion == "8":
            reset_all_data()

        elif opcion == "9":
            print(yellow("Saliendo..."))
            break

        else:
            print(red("Opción inválida. Intente nuevamente."))


if __name__ == "__main__":
    main()