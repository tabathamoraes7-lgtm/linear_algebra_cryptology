
import numpy as np
import string


MOD = 26


# --- 1. Alphabet mapping: A=0, B=1, ..., Z=25 ---
alphabet = string.ascii_uppercase
char_to_num = {ch: i for i, ch in enumerate(alphabet)}
num_to_char = {i: ch for ch, i in char_to_num.items()}


# --- 2. Key matrix A (3x3) for the Hill cipher ---
A = np.array([
    [2, 0, 1],
    [1, 1, 0],
    [0, 1, 2]
])


print("Key matrix A:\n", A)


# --- 3. Function to compute modular inverse of an integer ---
def egcd(a, b):
    # a * x + b * y = gcd(a, b)
    if b == 0:
        return (1, 0, a)  # return a because a*1 + b*0 = a
    x2, x1, y2, y1 = 1, 0, 0, 1
    while b > 0:  # while b is not 0
        # x1 and y1 are coefficients of the current remainder
        # x2 and y2 are coefficients of the previous remainder
        # Keep track of every coefficient
        # r = a - bq, in this case x1 = x2 - q*x1 and y1 = y2 - q*y1
        q = a // b
        a, b = b, a - q * b
        x2, x1 = x1, x2 - q * x1
        y2, y1 = y1, y2 - q * y1
    return x2, y2, a


def modinv(a, m):
    a %= m  # ensures 'a' is reduced to modulo 26 (safety reasons)
    x, _, g = egcd(a, m)  # underscore means variable will not be used
   
    # check if a and m are not coprime (inverse does not exist)
    if g != 1:  
        raise ValueError("No modular inverse exists")
    return x % m  # inverse is positive


# --- 4. Compute inverse of A modulo 26 ---


# calculate determinant
det = int(round(np.linalg.det(A)))  # rounds determinant of A to the nearest float and casts into integer
det_mod = det % MOD
det_inv = modinv(det_mod, MOD)  # computes modular inverse


# computes adjoint (or adjugate) of the A matrix, rounds to the nearest float, and casts to an integer matrix
adj = np.round(det * np.linalg.inv(A)).astype(int)  # adj(A) = det(A) * A^{-1}
A_inv = (det_inv * adj) % MOD  # modular inverse of matrix a


print("det(A) =", det, "≡", det_mod, "(mod 26)")
print("Inverse of A modulo 26:\n", A_inv)


# --- 5. Prepare the plaintext ---
plaintext = "HAVE _ MANY _ USES"
# Remove spaces and make uppercase
plaintext_clean = "".join(ch for ch in plaintext.upper() if ch.isalpha())
print("Clean plaintext:", plaintext_clean)


# Pad with 'X' if length is not a multiple of 3
block_size = 3
if len(plaintext_clean) % block_size != 0:
    plaintext_clean += "X" * (block_size - len(plaintext_clean) % block_size)
	
print("Padded plaintext:", plaintext_clean)


# Convert letters to numbers
plain_nums = [char_to_num[ch] for ch in plaintext_clean]


# Split into blocks of size 3
plain_blocks = [
    np.array(plain_nums[i:i+block_size])
    for i in range(0, len(plain_nums), block_size)
]


# --- 6. Encryption: c = A * p (mod 26) ---
cipher_blocks = [(A.dot(block) % MOD) for block in plain_blocks]  # computes dot product of each line in the matrix
cipher_nums = [int(x) for block in cipher_blocks for x in block]  # gets all numbers of each line in the matrix and converts to integer
ciphertext = "".join(num_to_char[n] for n in cipher_nums)  # converts num back to char, giving the cipher


print("Ciphertext:", ciphertext)


# --- 7. Decryption: p = A_inv * c (mod 26) ---
cipher_blocks_2 = [
    np.array(cipher_nums[i:i+block_size])
    for i in range(0, len(cipher_nums), block_size)
]


# uses the modular inverse of matrix A to decrypt the cipher
plain_blocks_rec = [(A_inv.dot(block) % MOD) for block in cipher_blocks_2]  
plain_nums_rec = [int(x) for block in plain_blocks_rec for x in block]
plaintext_rec = "".join(num_to_char[n] for n in plain_nums_rec)


print("Recovered plaintext (no spaces):", plaintext_rec)

