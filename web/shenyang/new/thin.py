import numpy as np

def zhang_suen(img):
    """Zhang-Suen thinning. img: binary uint8 (1=foreground). Returns skeleton uint8."""
    img = img.copy()
    changing = True
    while changing:
        changing = False
        # step 1
        P = img
        P2 = np.roll(P, -1, axis=0); P3 = np.roll(np.roll(P, -1, axis=0), 1, axis=1)
        P4 = np.roll(P, 1, axis=1);  P5 = np.roll(np.roll(P, 1, axis=0), 1, axis=1)
        P6 = np.roll(P, 1, axis=0);  P7 = np.roll(np.roll(P, 1, axis=0), -1, axis=1)
        P8 = np.roll(P, -1, axis=1); P9 = np.roll(np.roll(P, -1, axis=0), -1, axis=1)
        # A(P1): number of 0->1 transitions in sequence P2,P3,...,P9,P2
        seq = [P2, P3, P4, P5, P6, P7, P8, P9]
        A = np.zeros_like(P, dtype=np.int32)
        for i in range(8):
            A += ((seq[i] == 0) & (seq[(i+1) % 8] == 1)).astype(np.int32)
        B = P2 + P3 + P4 + P5 + P6 + P7 + P8 + P9
        m1 = P2 * P4 * P6
        m2 = P4 * P6 * P8
        cond = (P == 1) & (A == 1) & (B >= 2) & (B <= 6) & (m1 == 0) & (m2 == 0)
        # don't touch image border (roll wraps) - clear border
        cond[0, :] = False; cond[-1, :] = False; cond[:, 0] = False; cond[:, -1] = False
        if np.any(cond):
            img[cond] = 0
            changing = True
        # step 2
        P = img
        P2 = np.roll(P, -1, axis=0); P3 = np.roll(np.roll(P, -1, axis=0), 1, axis=1)
        P4 = np.roll(P, 1, axis=1);  P5 = np.roll(np.roll(P, 1, axis=0), 1, axis=1)
        P6 = np.roll(P, 1, axis=0);  P7 = np.roll(np.roll(P, 1, axis=0), -1, axis=1)
        P8 = np.roll(P, -1, axis=1); P9 = np.roll(np.roll(P, -1, axis=0), -1, axis=1)
        seq = [P2, P3, P4, P5, P6, P7, P8, P9]
        A = np.zeros_like(P, dtype=np.int32)
        for i in range(8):
            A += ((seq[i] == 0) & (seq[(i+1) % 8] == 1)).astype(np.int32)
        B = P2 + P3 + P4 + P5 + P6 + P7 + P8 + P9
        m1 = P2 * P4 * P8
        m2 = P2 * P6 * P8
        cond = (P == 1) & (A == 1) & (B >= 2) & (B <= 6) & (m1 == 0) & (m2 == 0)
        cond[0, :] = False; cond[-1, :] = False; cond[:, 0] = False; cond[:, -1] = False
        if np.any(cond):
            img[cond] = 0
            changing = True
    return img
