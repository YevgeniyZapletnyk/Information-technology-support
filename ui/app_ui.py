import os
import json
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from parser.log_parser import parse_log
from analyzer.anomaly_detector import detect_anomalies
from reports.report_generator import save_report
from utils.file_handler import validate_file
from utils.logger import setup_logger
import logging


CURRENT_DF = None
CURRENT_REPORT_PATH = None


def load_config():
    default_config = {
        "version": "1.1",
        "contamination": 0.1,
        "theme_color": "#e6f2ff"
    }
    try:
        with open("config.json", "r", encoding="utf-8") as f:
            user_config = json.load(f)
            default_config.update(user_config)
    except Exception:
        pass
    return default_config


def run_app():
    setup_logger()
    config = load_config()

    root = tk.Tk()
    root.title(f"Log Analyzer v{config['version']}")
    root.geometry("1200x750")
    root.configure(bg=config["theme_color"])

    style = ttk.Style()
    style.theme_use("clam")

    main_frame = tk.Frame(root, bg=config["theme_color"])
    main_frame.pack(fill="both", expand=True, padx=10, pady=10)

    top_frame = tk.Frame(main_frame, bg=config["theme_color"])
    top_frame.pack(fill="x", pady=(0, 10))

    center_frame = tk.Frame(main_frame, bg=config["theme_color"])
    center_frame.pack(fill="both", expand=True)

    left_frame = tk.Frame(center_frame, bg=config["theme_color"])
    left_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

    right_frame = tk.Frame(center_frame, bg=config["theme_color"], width=350)
    right_frame.pack(side="right", fill="y")

    chart_frame = tk.LabelFrame(
        left_frame, text="Графік аномалій", bg=config["theme_color"], padx=5, pady=5
    )
    chart_frame.pack(fill="both", expand=True, pady=(0, 10))

    report_frame = tk.LabelFrame(
        left_frame, text="Звіт", bg=config["theme_color"], padx=5, pady=5
    )
    report_frame.pack(fill="both", expand=True)

    table_frame = tk.LabelFrame(
        right_frame, text="Підозрілі записи", bg=config["theme_color"], padx=5, pady=5
    )
    table_frame.pack(fill="both", expand=True, pady=(0, 10))

    stats_frame = tk.LabelFrame(
        right_frame, text="Статистика", bg=config["theme_color"], padx=5, pady=5
    )
    stats_frame.pack(fill="x")

    file_label = tk.Label(top_frame, text="Лог-файл:", bg=config["theme_color"])
    file_label.pack(side="left", padx=(0, 5))

    file_entry = tk.Entry(top_frame, width=70)
    file_entry.pack(side="left", padx=(0, 5))

    def load_file():
        path = filedialog.askopenfilename(
            title="Оберіть лог-файл",
            filetypes=[("Log files", "*.txt *.log"), ("All files", "*.*")]
        )
        if path:
            file_entry.delete(0, tk.END)
            file_entry.insert(0, path)
            logging.info("Обрано файл: %s", path)

    browse_btn = tk.Button(top_frame, text="Обрати файл", command=load_file)
    browse_btn.pack(side="left", padx=5)

    report_text = tk.Text(report_frame, wrap="word", height=12)
    report_text.pack(fill="both", expand=True)

    columns = ("date", "level", "message", "value")
    tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)

    tree.heading("date", text="Дата")
    tree.heading("level", text="Рівень")
    tree.heading("message", text="Повідомлення")
    tree.heading("value", text="Значення")

    tree.column("date", width=140)
    tree.column("level", width=80)
    tree.column("message", width=220)
    tree.column("value", width=80)

    tree.pack(fill="both", expand=True)

    stats_total = tk.Label(stats_frame, text="Усього записів: 0", anchor="w", bg=config["theme_color"])
    stats_total.pack(fill="x")

    stats_anomalies = tk.Label(stats_frame, text="Аномалій: 0", anchor="w", bg=config["theme_color"])
    stats_anomalies.pack(fill="x")

    stats_percent = tk.Label(stats_frame, text="Відсоток аномалій: 0.00%", anchor="w", bg=config["theme_color"])
    stats_percent.pack(fill="x")

    legend_label = tk.Label(
        stats_frame,
        text="Легенда:\nСинє — нормальні записи\nЧервоне — аномалії",
        justify="left",
        anchor="w",
        bg=config["theme_color"]
    )
    legend_label.pack(fill="x", pady=(10, 0))

    canvas_widget = {"canvas": None}

    def clear_tree():
        for item in tree.get_children():
            tree.delete(item)

    def show_chart(df):
        if canvas_widget["canvas"] is not None:
            canvas_widget["canvas"].get_tk_widget().destroy()

        fig, ax = plt.subplots(figsize=(7, 4), dpi=100)

        normal_df = df[df["anomaly"] == 1]
        anomaly_df = df[df["anomaly"] == -1]

        ax.scatter(normal_df.index, normal_df["value"], label="Нормальні", marker="o")
        ax.scatter(anomaly_df.index, anomaly_df["value"], label="Аномалії", marker="x")

        ax.set_title("Виявлення аномалій у логах")
        ax.set_xlabel("Номер запису")
        ax.set_ylabel("Числове значення")
        ax.legend()
        ax.grid(True)

        canvas = FigureCanvasTkAgg(fig, master=chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

        canvas_widget["canvas"] = canvas

    def show_report(df, source_path, saved_path):
        total = len(df)
        anomalies = len(df[df["anomaly"] == -1])
        percent = (anomalies / total * 100) if total else 0

        level_counts = df["level"].value_counts().to_dict()

        report_lines = [
            "ЗВІТ ПРО АНАЛІЗ ЛОГ-ФАЙЛУ",
            "=" * 40,
            f"Файл: {source_path}",
            f"Усього записів: {total}",
            f"Кількість аномалій: {anomalies}",
            f"Відсоток аномалій: {percent:.2f}%",
            "",
            "Розподіл за рівнями:",
            f"INFO: {level_counts.get('INFO', 0)}",
            f"WARNING: {level_counts.get('WARNING', 0)}",
            f"ERROR: {level_counts.get('ERROR', 0)}",
            "",
            f"Звіт збережено у: {saved_path}",
            "",
            "Підозрілі записи:"
        ]

        anomaly_rows = df[df["anomaly"] == -1][["date", "level", "message", "value"]]

        if anomaly_rows.empty:
            report_lines.append("Аномалій не знайдено.")
        else:
            for _, row in anomaly_rows.iterrows():
                report_lines.append(
                    f"- {row['date']} | {row['level']} | {row['message']} | {row['value']}"
                )

        report_text.delete("1.0", tk.END)
        report_text.insert(tk.END, "\n".join(report_lines))

    def analyze():
        global CURRENT_DF, CURRENT_REPORT_PATH

        try:
            path = file_entry.get().strip()
            validate_file(path)

            df = parse_log(path)
            if df.empty:
                raise ValueError("У лог-файлі немає коректних записів для аналізу.")

            result = detect_anomalies(df, contamination=config["contamination"])
            CURRENT_DF = result

            reports_dir = "reports"
            os.makedirs(reports_dir, exist_ok=True)
            report_path = os.path.join(reports_dir, "output.csv")
            save_report(result, report_path)
            CURRENT_REPORT_PATH = report_path

            clear_tree()
            anomaly_rows = result[result["anomaly"] == -1]

            for _, row in anomaly_rows.iterrows():
                tree.insert(
                    "",
                    tk.END,
                    values=(row["date"], row["level"], row["message"], row["value"])
                )

            total = len(result)
            anomalies = len(anomaly_rows)
            percent = (anomalies / total * 100) if total else 0

            stats_total.config(text=f"Усього записів: {total}")
            stats_anomalies.config(text=f"Аномалій: {anomalies}")
            stats_percent.config(text=f"Відсоток аномалій: {percent:.2f}%")

            show_chart(result)
            show_report(result, path, report_path)

            logging.info("Аналіз успішно виконано. Аномалій: %s", anomalies)
            messagebox.showinfo("Успіх", "Аналіз завершено успішно.")

        except Exception as e:
            logging.error("Помилка аналізу: %s", str(e))
            messagebox.showerror("Помилка", str(e))

    def save_report_as():
        global CURRENT_DF

        try:
            if CURRENT_DF is None:
                messagebox.showwarning("Попередження", "Спочатку виконайте аналіз.")
                return

            save_path = filedialog.asksaveasfilename(
                title="Зберегти звіт",
                defaultextension=".csv",
                filetypes=[
                    ("CSV files", "*.csv"),
                    ("JSON files", "*.json"),
                    ("Text files", "*.txt")
                ]
            )

            if not save_path:
                return

            if save_path.endswith(".txt"):
                with open(save_path, "w", encoding="utf-8") as f:
                    f.write(report_text.get("1.0", tk.END))
            else:
                save_report(CURRENT_DF, save_path)

            logging.info("Звіт збережено вручну: %s", save_path)
            messagebox.showinfo("Успіх", f"Звіт збережено:\n{save_path}")

        except Exception as e:
            logging.error("Помилка збереження звіту: %s", str(e))
            messagebox.showerror("Помилка", str(e))

    analyze_btn = tk.Button(top_frame, text="Аналізувати", command=analyze)
    analyze_btn.pack(side="left", padx=5)

    save_btn = tk.Button(top_frame, text="Зберегти звіт", command=save_report_as)
    save_btn.pack(side="left", padx=5)

    root.mainloop()
