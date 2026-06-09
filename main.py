import os
import tkinter as tk
from tkinter import filedialog, messagebox

import customtkinter as ctk

from app.pdf_reader import MAX_FILE_SIZE_MB, PDFReadError, read_pdf
from app.qa_engine import answer_question
from app.storage import HistoryStore
from app.summarizer import summarize_text


APP_TITLE = "Smart PDF Assistant"


class SmartPDFAssistant(ctk.CTk):
    """Main desktop window for uploading, summarizing, and querying a PDF."""

    def __init__(self):
        super().__init__()

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title(APP_TITLE)
        self.geometry("1100x720")
        self.minsize(940, 620)

        self.pdf_path = None
        self.pdf_text = ""
        self.pdf_info = None
        self.history_store = HistoryStore()

        self._build_layout()
        self._load_history()

    def _build_layout(self):
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, corner_radius=0, fg_color="#111827")
        header.grid(row=0, column=0, columnspan=2, sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        title = ctk.CTkLabel(
            header,
            text=APP_TITLE,
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color="#f9fafb",
        )
        title.grid(row=0, column=0, sticky="w", padx=24, pady=(18, 4))

        subtitle = ctk.CTkLabel(
            header,
            text="Offline PDF summary and question answering from your document text.",
            font=ctk.CTkFont(size=13),
            text_color="#9ca3af",
        )
        subtitle.grid(row=1, column=0, sticky="w", padx=24, pady=(0, 18))

        self.upload_button = ctk.CTkButton(
            header,
            text="Upload PDF",
            command=self.upload_pdf,
            height=38,
            fg_color="#2563eb",
            hover_color="#1d4ed8",
        )
        self.upload_button.grid(row=0, column=1, rowspan=2, sticky="e", padx=24, pady=18)

        left = ctk.CTkFrame(self, fg_color="#0f172a", corner_radius=0)
        left.grid(row=1, column=0, sticky="nsew")
        left.grid_columnconfigure(0, weight=1)
        left.grid_rowconfigure(3, weight=1)

        info_frame = ctk.CTkFrame(left, fg_color="#111827", corner_radius=8)
        info_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 12))
        info_frame.grid_columnconfigure((0, 1, 2), weight=1)

        self.file_name_label = self._info_tile(info_frame, "File", "No PDF selected", 0)
        self.pages_label = self._info_tile(info_frame, "Pages", "0", 1)
        self.chars_label = self._info_tile(info_frame, "Characters", "0", 2)

        actions = ctk.CTkFrame(left, fg_color="transparent")
        actions.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 12))
        actions.grid_columnconfigure(0, weight=1)

        self.summarize_button = ctk.CTkButton(
            actions,
            text="Summarize",
            command=self.summarize_pdf,
            height=38,
            state="disabled",
        )
        self.summarize_button.grid(row=0, column=0, sticky="w")

        self.clear_button = ctk.CTkButton(
            actions,
            text="Clear",
            command=self.clear_all,
            height=38,
            fg_color="#374151",
            hover_color="#4b5563",
        )
        self.clear_button.grid(row=0, column=1, sticky="e", padx=(10, 0))

        summary_label = ctk.CTkLabel(
            left,
            text="Summary / Answer",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color="#e5e7eb",
        )
        summary_label.grid(row=2, column=0, sticky="w", padx=20, pady=(4, 6))

        self.output_box = ctk.CTkTextbox(
            left,
            wrap="word",
            font=ctk.CTkFont(size=14),
            fg_color="#111827",
            text_color="#f3f4f6",
            border_width=1,
            border_color="#1f2937",
        )
        self.output_box.grid(row=3, column=0, sticky="nsew", padx=20, pady=(0, 20))
        self.output_box.insert("1.0", "Upload a PDF to begin.")
        self.output_box.configure(state="disabled")

        qa_frame = ctk.CTkFrame(left, fg_color="#111827", corner_radius=8)
        qa_frame.grid(row=4, column=0, sticky="ew", padx=20, pady=(0, 20))
        qa_frame.grid_columnconfigure(0, weight=1)

        self.question_entry = ctk.CTkEntry(
            qa_frame,
            placeholder_text="Ask a question about the selected PDF...",
            height=42,
            font=ctk.CTkFont(size=14),
            state="disabled",
        )
        self.question_entry.grid(row=0, column=0, sticky="ew", padx=12, pady=12)
        self.question_entry.bind("<Return>", lambda _event: self.ask_question())

        self.ask_button = ctk.CTkButton(
            qa_frame,
            text="Ask",
            command=self.ask_question,
            height=42,
            width=90,
            state="disabled",
        )
        self.ask_button.grid(row=0, column=1, sticky="e", padx=(0, 12), pady=12)

        right = ctk.CTkFrame(self, fg_color="#111827", corner_radius=0)
        right.grid(row=1, column=1, sticky="nsew")
        right.grid_rowconfigure(1, weight=1)
        right.grid_columnconfigure(0, weight=1)

        history_header = ctk.CTkLabel(
            right,
            text="Question History",
            font=ctk.CTkFont(size=17, weight="bold"),
            text_color="#f9fafb",
        )
        history_header.grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))

        self.history_box = ctk.CTkTextbox(
            right,
            wrap="word",
            font=ctk.CTkFont(size=13),
            fg_color="#0f172a",
            text_color="#d1d5db",
            border_width=1,
            border_color="#1f2937",
        )
        self.history_box.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        self.history_box.configure(state="disabled")

    def _info_tile(self, parent, label, value, column):
        frame = ctk.CTkFrame(parent, fg_color="#0f172a", corner_radius=8)
        frame.grid(row=0, column=column, sticky="ew", padx=10, pady=10)

        label_widget = ctk.CTkLabel(
            frame,
            text=label,
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#9ca3af",
        )
        label_widget.pack(anchor="w", padx=12, pady=(10, 0))

        value_widget = ctk.CTkLabel(
            frame,
            text=value,
            font=ctk.CTkFont(size=15),
            text_color="#f9fafb",
            anchor="w",
        )
        value_widget.pack(anchor="w", padx=12, pady=(2, 10))
        return value_widget

    def upload_pdf(self):
        path = filedialog.askopenfilename(
            title="Select PDF",
            filetypes=[("PDF files", "*.pdf")],
        )
        if not path:
            return

        try:
            info = read_pdf(path)
        except PDFReadError as exc:
            self._show_error(str(exc))
            return

        self.pdf_path = path
        self.pdf_text = info.text
        self.pdf_info = info
        self._set_pdf_loaded_state(True)
        self._update_file_info()
        self._set_output(
            "PDF loaded successfully.\n\n"
            "Use Summarize or ask a question. Answers are created only from extracted PDF text."
        )

    def summarize_pdf(self):
        if not self._require_pdf_text():
            return

        summary = summarize_text(self.pdf_text)
        self._set_output(summary)

    def ask_question(self):
        if not self._require_pdf_text():
            return

        question = self.question_entry.get().strip()
        if not question:
            self._show_error("Please enter a question first.")
            return

        answer = answer_question(self.pdf_text, question)
        self._set_output(answer)
        self.history_store.add_entry(question, answer, self.pdf_info.file_name)
        self.question_entry.delete(0, tk.END)
        self._load_history()

    def clear_all(self):
        self.pdf_path = None
        self.pdf_text = ""
        self.pdf_info = None
        self._set_pdf_loaded_state(False)
        self.file_name_label.configure(text="No PDF selected")
        self.pages_label.configure(text="0")
        self.chars_label.configure(text="0")
        self.question_entry.delete(0, tk.END)
        self._set_output("Upload a PDF to begin.")

    def _require_pdf_text(self):
        if not self.pdf_path:
            self._show_error("No PDF selected. Please upload a PDF first.")
            return False

        if not self.pdf_text.strip():
            self._show_error("The selected PDF does not contain extractable text.")
            return False

        return True

    def _update_file_info(self):
        self.file_name_label.configure(text=os.path.basename(self.pdf_path))
        self.pages_label.configure(text=str(self.pdf_info.page_count))
        self.chars_label.configure(text=f"{self.pdf_info.character_count:,}")

    def _set_pdf_loaded_state(self, loaded):
        state = "normal" if loaded else "disabled"
        self.summarize_button.configure(state=state)
        self.ask_button.configure(state=state)
        self.question_entry.configure(state=state)

    def _set_output(self, text):
        self.output_box.configure(state="normal")
        self.output_box.delete("1.0", tk.END)
        self.output_box.insert("1.0", text)
        self.output_box.configure(state="disabled")

    def _load_history(self):
        entries = self.history_store.load()
        self.history_box.configure(state="normal")
        self.history_box.delete("1.0", tk.END)

        if not entries:
            self.history_box.insert("1.0", "No questions yet.")
        else:
            for entry in reversed(entries[-50:]):
                self.history_box.insert(
                    tk.END,
                    f"PDF: {entry.get('file_name', 'Unknown')}\n"
                    f"Q: {entry.get('question', '')}\n"
                    f"A: {entry.get('answer', '')}\n"
                    f"{'-' * 42}\n",
                )

        self.history_box.configure(state="disabled")

    def _show_error(self, message):
        messagebox.showerror(APP_TITLE, message)


if __name__ == "__main__":
    app = SmartPDFAssistant()
    app.mainloop()
