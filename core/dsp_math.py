import math


def calculate_conexant_biquads(freq, gain_db, q, sample_rate):
    A = math.pow(10, gain_db / 40.0)
    w0 = 2 * math.pi * (freq / sample_rate)
    alpha = math.sin(w0) / (2 * q)

    b0 = 1 + alpha * A
    b1 = -2 * math.cos(w0)
    b2 = 1 - alpha * A
    a0 = 1 + alpha / A
    a1 = -2 * math.cos(w0)
    a2 = 1 - alpha / A

    # normalize
    b0 /= a0
    b1 /= a0
    b2 /= a0
    a1 /= a0
    a2 /= a0

    # scale to Q2.22 format (2^22)
    scale_factor = 2**22

    # conexant expects A1 and A2 to be inverted
    B0_int = int(round(b0 * scale_factor))
    B1_int = int(round(b1 * scale_factor))
    B2_int = int(round(b2 * scale_factor))
    A0_int = int(round(-a1 * scale_factor))
    A1_int = int(round(-a2 * scale_factor))

    return B0_int, B1_int, B2_int, A0_int, A1_int
