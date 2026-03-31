
import huffman
class CompressionModule:
    secret_message = "This is a confidential message that needs to be hidden securely."

    @staticmethod
    def huffman_compress(message):
        if not message:
            return '', {}
        # This creates the frequency table your video mentioned
        freq_table = [(char, message.count(char)) for char in set(message)]
        codec = huffman.codebook(freq_table)

        # This replaces each character with a variable number of bits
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


# --- TEST AND PRINT OUTPUT ---
msg = CompressionModule.secret_message
compressed_bits, my_codec = CompressionModule.huffman_compress(msg)
original_size_7bit = len(msg) * 7
original_size_8bit = len(msg) * 8

print(f"Message: {msg}")
print(f"Total Characters: {len(msg)}")
print(f"Bits if using 7-bit logic: {original_size_7bit}")
print(f"Bits if using 8-bit logic: {original_size_8bit}")
print(f"Actual Huffman Bits used:  {len(compressed_bits)}")
print(f"Compressed Bitstream: {compressed_bits}")