import struct
import time

import usb.core
import usb.util

from core.dsp_math import calculate_conexant_biquads


class FreeDSP_USB:
    def __init__(self):
        self.vid = 0x35D8
        self.pid = 0x1496
        self.dev = None
        self.is_initialized = False

    def connect(self):
        devices = list(
            usb.core.find(find_all=True, idVendor=self.vid, idProduct=self.pid)
        )
        if not devices:
            raise ValueError("Moondrop FreeDSP not found")
        self.dev = devices[0]

        if self.dev.is_kernel_driver_active(3):
            try:
                self.dev.detach_kernel_driver(3)
            except usb.core.USBError as e:
                raise ValueError(f"Could not detach kernel driver: {e}")
        try:
            usb.util.claim_interface(self.dev, 3)
        except usb.core.USBError:
            pass

    def disconnect(self):
        if self.dev is not None:
            try:
                usb.util.dispose_resources(self.dev)
            except Exception:
                pass
            self.dev = None
            self.is_initialized = False

    def _send_command(self, command_id, data_list):
        if self.dev is None:
            raise ValueError("Device not connected.")

        app_module_id = 0xB32D2300
        data_list = list(data_list)
        while len(data_list) < 13:
            data_list.append(0)
        data_list = data_list[:13]

        header = struct.pack("<BBhhI", 1, 13, 0, command_id, app_module_id)
        data_bytes = struct.pack("<" + ("i" * 13), *data_list)
        payload = (header + data_bytes).ljust(64, b"\x00")

        self.dev.ctrl_transfer(0x21, 0x09, 0x0201, 3, payload, timeout=1000)
        try:
            self.dev.ctrl_transfer(0xA1, 0x01, 0x0101, 3, 64, timeout=500)
        except Exception:
            pass

    def init_dsp(self):
        if self.dev is None:
            self.connect()
        self._send_command(188, [1])
        self._send_command(187, [0])
        self.is_initialized = True

    def send_all_eq_bands(self, bands_data):
        if self.dev is None:
            self.connect()
        if not self.is_initialized:
            self.init_dsp()

        sample_rates = {4: 44100, 5: 48000, 6: 96000, 7: 192000, 8: 384000}

        for i, band in enumerate(bands_data):
            band_index = i + 1
            freq = band["freq"]
            gain = band["gain"]
            q = band["q"]

            ui_params = [0, band_index, int(freq), int(q * 256), 0, int(gain)]
            self._send_command(220, ui_params)

            for sr_index, sr_hz in sample_rates.items():
                b0, b1, b2, a0, a1 = calculate_conexant_biquads(
                    freq, gain, q, sample_rate=sr_hz
                )
                sr_data = [sr_index, band_index, 3, b0, b1, b2, a0, a1]
                self._send_command(220, sr_data)

        # commit and reboot chip stream
        self._send_command(220, [255])
        time.sleep(1.0)
        self.disconnect()
