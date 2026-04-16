import tkinter as tk
from tkinter import messagebox, ttk

from core.usb_driver import FreeDSP_USB


class FreeDSPApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Moondrop FreeDSP Control Panel")
        self.root.geometry("600x550")
        self.root.configure(padx=20, pady=20)

        self.dsp = FreeDSP_USB()
        self.band_vars = []

        tk.Label(
            root, text="FreeDSP Equalizer", font=("Arial", 16, "bold")
        ).pack(pady=(0, 15))

        header_frame = tk.Frame(root)
        header_frame.pack(fill="x")
        headers = ["Band", "Freq (Hz)", "Gain Slider", "Gain (dB)", "Q Factor"]
        widths = [5, 10, 20, 10, 10]
        for col, (text, width) in enumerate(zip(headers, widths)):
            tk.Label(
                header_frame,
                text=text,
                width=width,
                font=("Arial", 10, "bold"),
                anchor="w",
            ).grid(row=0, column=col, padx=5)

        default_freqs = [31, 62, 125, 250, 500, 1000, 2000, 4000, 8000]

        self.grid_frame = tk.Frame(root)
        self.grid_frame.pack(fill="x", pady=10)

        for i in range(9):
            freq_var = tk.DoubleVar(value=default_freqs[i])
            gain_var = tk.DoubleVar(value=0.0)
            q_var = tk.DoubleVar(value=1.0)

            self.band_vars.append({"freq": freq_var, "gain": gain_var, "q": q_var})

            tk.Label(self.grid_frame, text=f"#{i + 1}", width=5, anchor="w").grid(
                row=i, column=0, padx=5, pady=5
            )
            tk.Entry(self.grid_frame, textvariable=freq_var, width=10).grid(
                row=i, column=1, padx=5, pady=5
            )

            slider = ttk.Scale(
                self.grid_frame,
                from_=-15.0,
                to=15.0,
                orient="horizontal",
                variable=gain_var,
                length=140,
            )
            slider.grid(row=i, column=2, padx=5, pady=5)

            tk.Entry(self.grid_frame, textvariable=gain_var, width=10).grid(
                row=i, column=3, padx=5, pady=5
            )
            tk.Entry(self.grid_frame, textvariable=q_var, width=10).grid(
                row=i, column=4, padx=5, pady=5
            )

        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=20)

        tk.Button(
            btn_frame, text="Reset to Flat", command=self.reset_flat, width=15
        ).grid(row=0, column=0, padx=10)
        tk.Button(
            btn_frame,
            text="Apply All to FreeDSP",
            command=self.apply_all,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 11, "bold"),
            width=20,
        ).grid(row=0, column=1, padx=10)

        self.status_label = tk.Label(root, text="Ready", fg="gray", font=("Arial", 10))
        self.status_label.pack()

    def reset_flat(self):
        for band in self.band_vars:
            band["gain"].set(0.0)
            band["q"].set(1.0)

    def apply_all(self):
        try:
            self.status_label.config(text="Uploading payload to DSP...", fg="blue")
            self.root.update()

            bands_data = []
            for band in self.band_vars:
                bands_data.append(
                    {
                        "freq": band["freq"].get(),
                        "gain": band["gain"].get(),
                        "q": band["q"].get(),
                    }
                )

            self.dsp.send_all_eq_bands(bands_data)
            self.status_label.config(
                text="Success: Profile flashed to NVRAM!", fg="green"
            )
        except Exception as e:
            messagebox.showerror("USB Transmission Error", str(e))
            self.status_label.config(
                text="Failed to communicate with device.", fg="red"
            )
