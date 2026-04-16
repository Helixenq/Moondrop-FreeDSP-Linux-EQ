# FreeDSP Linux Equalizer Controller

A Linux control app and USB driver for the Moondrop FreeDSP cable

In this project I use reversed HID protocol of the Conexant DSP chip, bypassing the need for an Android emulator. It's using standard Biquad coefficients, then scales them to Q2.22 32-bit fixed-point integers, then flashes them onto hardware's NVRAM over USB.

--

## Important Hardware Warning and Disclaimer
**USE AT YOUR OWN RISK.** This tool is provided "as is," without warranty of any kind. By using this software, you agree that the author is not responsible for any damage to your hardware, bricked devices, hearing damage, or voided warranties.

This tool commits EQ settings right into hardware's flash memory via Command 220. **Flash memory has a limited number of write cycles**

Do not modify this code to bind the USB transfer function to some continuosly updating UI element like slider and all. 'apply_all()' function should be used only when writing to device for preserving the lifespan. **ELSE IT WILL COOK YOUR DEVICE.**

--


## Installation
1. Install Python requirments: `pip install -r requirements.txt`
2. Allow user access to the USB hardware: 
   ```bash
   sudo cp rules/99-freedsp.rules /etc/udev/rules.d/
   sudo udevadm control --reload-rules
   sudo udevadm trigger
