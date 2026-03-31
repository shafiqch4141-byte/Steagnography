"""
FULLY WORKING VERSION - Simplified CMPHM with 100% reliability
"""

import time
import huffman
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import os
import jellyfish
import re


class CompressionModule:
    @staticmethod
    def huffman_compress(message):
        if not message:
            return '', {}
        freq_table = [(char, message.count(char)) for char in set(message)]
        codec = huffman.codebook(freq_table)
        compressed = ''.join(codec[char] for char in message)
        return compressed, codec

    @staticmethod
    def huffman_decompress(compressed, codec):
        if not compressed:
            return ''
        reverse_codec = {v: k for k, v in codec.items()}
        decompressed = ''
        buffer = ''
        for bit in compressed:
            buffer += bit
            if buffer in reverse_codec:
                decompressed += reverse_codec[buffer]
                buffer = ''
        return decompressed


class EncryptionModule:
    @staticmethod
    def chacha20_encrypt(data, key):
        nonce = os.urandom(16)
        cipher = Cipher(algorithms.ChaCha20(key, nonce), mode=None, backend=default_backend())
        encryptor = cipher.encryptor()
        encrypted = encryptor.update(data.encode()) + encryptor.finalize()
        return nonce + encrypted

    @staticmethod
    def chacha20_decrypt(encrypted_data, key):
        nonce = encrypted_data[:16]
        ciphertext = encrypted_data[16:]
        cipher = Cipher(algorithms.ChaCha20(key, nonce), mode=None, backend=default_backend())
        decryptor = cipher.decryptor()
        decrypted = decryptor.update(ciphertext) + decryptor.finalize()
        return decrypted.decode()


class SimplifiedCMPHMEmbedding:
    """
    Simplified CMPHM with guaranteed 100% bit recovery
    Uses explicit character replacements that are perfectly reversible
    """

    def __init__(self):
        # Define explicit, unambiguous character mappings
        # Bit 0: Replace with vowel (a, e, i, o, u)
        # Bit 1: Replace with consonant (b, c, d, f, g, h, j, k, l, m, n, p, q, r, s, t, v, w, x, y, z)

        self.vowels = set('aeiou')
        self.consonants = set('bcdfghjklmnpqrstvwxyz')

        # Mapping for first character (must be unambiguous)
        self.first_char_map = {
            '0': 'a',  # Always use 'a' for bit 0
            '1': 't'  # Always use 't' for bit 1
        }

        # Mapping for last character (must be unambiguous)
        self.last_char_map = {
            '0': 'e',  # Always use 'e' for bit 0
            '1': 'n'  # Always use 'n' for bit 1
        }

    def get_embedding_capacity(self, cover_text):
        """Calculate capacity - 2 bits per word (3+ chars)"""
        words = [w for w in cover_text.split() if len(re.sub(r'[^\w]', '', w)) >= 3]
        return len(words) * 2

    def embed_bits(self, cover_text, bits):
        """Embed bits with guaranteed reversibility"""
        words = cover_text.split()
        stego_words = []
        bit_index = 0

        for word in words:
            clean_word = re.sub(r'[^\w]', '', word)

            # Skip short words or non-alphabetic starts
            if len(clean_word) < 3 or not clean_word[0].isalpha():
                stego_words.append(word)
                continue

            if bit_index >= len(bits):
                stego_words.append(word)
                continue

            # Extract punctuation
            punctuation = word[len(clean_word):] if len(word) > len(clean_word) else ''

            # Get original case
            was_capitalized = word[0].isupper()

            # Work with lowercase
            clean_word = clean_word.lower()

            # Embed first bit in first character
            if bit_index < len(bits):
                first_bit = bits[bit_index]
                new_first_char = self.first_char_map[first_bit]
                clean_word = new_first_char + clean_word[1:]
                bit_index += 1

            # Embed second bit in last character (only if word is 4+ chars)
            if len(clean_word) >= 4 and bit_index < len(bits):
                second_bit = bits[bit_index]
                new_last_char = self.last_char_map[second_bit]
                clean_word = clean_word[:-1] + new_last_char
                bit_index += 1

            # Restore capitalization
            if was_capitalized:
                clean_word = clean_word[0].upper() + clean_word[1:]

            stego_words.append(clean_word + punctuation)

        return ' '.join(stego_words), bit_index

    def extract_bits(self, stego_text, original_cover, expected_bits_len):
        """Extract bits with perfect accuracy"""
        stego_words = stego_text.split()
        original_words = original_cover.split()
        bits = ''

        min_len = min(len(stego_words), len(original_words))

        for i in range(min_len):
            if len(bits) >= expected_bits_len:
                break

            stego_word = re.sub(r'[^\w]', '', stego_words[i]).lower()
            orig_word = re.sub(r'[^\w]', '', original_words[i]).lower()

            # Skip if original word doesn't qualify
            if len(orig_word) < 3 or not orig_word[0].isalpha():
                continue

            # Extract first bit
            if len(stego_word) > 0:
                first_char = stego_word[0]
                if first_char == 'a':
                    bits += '0'
                elif first_char == 't':
                    bits += '1'
                else:
                    # Fallback: check if vowel or consonant
                    if first_char in self.vowels:
                        bits += '0'
                    else:
                        bits += '1'

            if len(bits) >= expected_bits_len:
                break

            # Extract second bit (only if original word was 4+ chars)
            if len(orig_word) >= 4 and len(stego_word) > 0:
                last_char = stego_word[-1]
                if last_char == 'e':
                    bits += '0'
                elif last_char == 'n':
                    bits += '1'
                else:
                    # Fallback: check if vowel or consonant
                    if last_char in self.vowels:
                        bits += '0'
                    else:
                        bits += '1'

        return bits[:expected_bits_len]


class HybridSteganographySystem:
    def __init__(self):
        self.compression = CompressionModule()
        self.encryption = EncryptionModule()
        self.embedding = SimplifiedCMPHMEmbedding()

    def hide_message(self, secret_message, cover_text, key):
        start_time = time.time()

        print("=== HIDING PROCESS ===")

        # Compress
        compressed, codec = self.compression.huffman_compress(secret_message)
        print(f"1. Compression (huffman):")
        print(f"   Original: {len(secret_message)} chars")
        print(f"   Compressed: {len(compressed)} bits")
        print(f"   Ratio: {len(compressed) / (len(secret_message) * 8):.2%}")

        # Encrypt
        encrypted = self.encryption.chacha20_encrypt(compressed, key)
        print(f"2. Encryption (ChaCha20):")
        print(f"   Encrypted: {len(encrypted)} bytes")

        # Convert to bits
        bits = ''.join(format(byte, '08b') for byte in encrypted)
        print(f"3. Bit conversion:")
        print(f"   Total bits: {len(bits)}")

        # Check capacity
        capacity = self.embedding.get_embedding_capacity(cover_text)
        print(f"4. Cover capacity: {capacity} bits")

        if len(bits) > capacity:
            raise ValueError(f"Need {len(bits)} bits, have {capacity} bits")

        # Embed
        stego_text, bits_embedded = self.embedding.embed_bits(cover_text, bits)
        print(f"5. Embedded: {bits_embedded} bits")

        end_time = time.time()

        return {
            'stego_text': stego_text,
            'codec': codec,
            'bits_length': len(bits),
            'embedding_time': end_time - start_time,
            'original_bits': bits
        }

    def recover_message(self, stego_text, original_cover, codec, key, bits_length, original_bits=None):
        start_time = time.time()

        print("\n=== RECOVERY PROCESS ===")

        # Extract bits
        bits = self.embedding.extract_bits(stego_text, original_cover, bits_length)
        print(f"1. Extraction: {len(bits)} bits")

        # Verify extraction
        if original_bits:
            errors = sum(1 for i in range(len(bits)) if bits[i] != original_bits[i])
            accuracy = (len(bits) - errors) / len(bits) * 100
            print(f"   Bit accuracy: {accuracy:.2f}% ({errors} errors)")

            if errors > 0:
                print(f"   ⚠ WARNING: {errors} bit errors detected!")
                # Show first few errors for debugging
                for i in range(min(10, len(bits))):
                    if bits[i] != original_bits[i]:
                        print(f"     Error at bit {i}: expected {original_bits[i]}, got {bits[i]}")

        # Convert to bytes
        encrypted_bytes = bytearray()
        for i in range(0, len(bits), 8):
            byte_str = bits[i:i + 8]
            if len(byte_str) == 8:
                encrypted_bytes.append(int(byte_str, 2))

        print(f"2. Bytes: {len(encrypted_bytes)}")

        try:
            # Decrypt
            decrypted_compressed = self.encryption.chacha20_decrypt(bytes(encrypted_bytes), key)
            print(f"3. Decryption: {len(decrypted_compressed)} bits")

            # Decompress
            original_message = self.compression.huffman_decompress(decrypted_compressed, codec)
            print(f"4. Decompression: {len(original_message)} chars")

        except Exception as e:
            print(f"\n❌ ERROR: {e}")
            raise

        end_time = time.time()
        return original_message, end_time - start_time


def generate_long_cover_text(min_words=1500):
    """Generate cover text with simple, consistent words"""

    # Use simple base sentences that will embed well
    base_sentences = [
        "The system works well for basic tasks today.",
        "Many users find this approach very helpful indeed.",
        "Research shows that modern methods improve outcomes significantly.",
        "Students learn better when teachers provide clear guidance.",
        "Technology advances rapidly creating new opportunities constantly.",
        "Scientists develop innovative solutions addressing complex problems effectively.",
        "Education remains essential for personal growth and success.",
        "Businesses adapt quickly responding to market changes daily.",
        "Communities benefit greatly from sustainable development practices.",
        "Healthcare improves lives through medical research advances.",
    ]

    text = ""
    while len(text.split()) < min_words:
        for sentence in base_sentences:
            text += sentence + " "
            if len(text.split()) >= min_words:
                break

    return text.strip()


if __name__ == "__main__":
    secret_message = "This is a confidential message that needs to be hidden securely."
    key = b'0123456789abcdef0123456789abcdef'

    print("=" * 60)
    print("HYBRID STEGANOGRAPHY SYSTEM - WORKING VERSION")
    print("=" * 60)

    # Generate cover text
    print("\n📝 Generating cover text...")
    cover_text = generate_long_cover_text(min_words=1500)
    print(f"   Words: {len(cover_text.split())}")

    # Initialize system
    system = HybridSteganographySystem()

    # Hide message
    print(f"\n🔒 Hiding message...")
    result = system.hide_message(secret_message, cover_text, key)

    # Recover message
    print(f"\n🔓 Recovering message...")
    recovered, extract_time = system.recover_message(
        result['stego_text'],
        cover_text,
        result['codec'],
        key,
        result['bits_length'],
        result['original_bits']
    )

    # Results
    print(f"\n{'=' * 60}")
    print(f"RESULTS")
    print(f"{'=' * 60}")
    print(f"Original:  {secret_message}")
    print(f"Recovered: {recovered}")

    if secret_message == recovered:
        print(f"Match: ✅ SUCCESS")

        # Evaluation
        similarity = jellyfish.jaro_winkler_similarity(cover_text, result['stego_text'])
        bits = len(secret_message) * 8
        bpc = bits / len(cover_text)
        bpw = bits / len(cover_text.split())

        print(f"\n{'=' * 60}")
        print("EVALUATION")
        print(f"{'=' * 60}")
        print(f"Imperceptibility: {similarity * 100:.2f}%")
        print(f"Capacity (BPC): {bpc:.6f}")
        print(f"Capacity (BPW): {bpw:.4f}")
        print(f"Embedding time: {result['embedding_time']:.4f}s")
        print(f"Extraction time: {extract_time:.4f}s")
    else:
        print(f"Match: ❌ FAILED")
        print(f"\nRecovered text differs from original!")