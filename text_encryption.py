import os
import hashlib
from cryptography.hazmat.primitives.ciphers import Cipher, modes
from cryptography.hazmat.decrepit.ciphers.algorithms import TripleDES
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.backends import default_backend
import base64

class TextEncryptor:
    def __init__(self):
        self.rsa_private_key = None
        self.rsa_public_key = None
        self.aes_key = None
        self.des_key = None

    def generate_rsa_keys(self):
        """Generate RSA key pair"""
        self.rsa_private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        self.rsa_public_key = self.rsa_private_key.public_key()

    def derive_key(self, user_key, length):
        """Derive a fixed-length key from user input using SHA-256"""
        if not isinstance(user_key, bytes):
            user_key = str(user_key).encode()
        hashed_key = hashlib.sha256(user_key).digest()
        return hashed_key[:length]

    def aes_encrypt(self, text, key):
        """Encrypt text using AES-256-CBC"""
        from cryptography.hazmat.primitives.ciphers.algorithms import AES
        if len(key) != 32:
            raise ValueError("AES key must be 32 bytes long")
        
        self.aes_key = key
        
        iv = os.urandom(16)
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        encryptor = cipher.encryptor()
        
        padding_length = 16 - (len(text) % 16)
        padded_text = text.encode() + (b' ' * padding_length)
        
        ciphertext = encryptor.update(padded_text) + encryptor.finalize()
        return base64.b64encode(iv + ciphertext).decode()

    def aes_decrypt(self, ciphertext, key):
        """Decrypt AES-encrypted text"""
        from cryptography.hazmat.primitives.ciphers.algorithms import AES
        if len(key) != 32:
            raise ValueError("AES key must be 32 bytes long")
        
        data = base64.b64decode(ciphertext)
        iv = data[:16]
        ciphertext = data[16:]
        
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        
        plaintext = decryptor.update(ciphertext) + decryptor.finalize()
        return plaintext.decode().rstrip()

    def des_encrypt(self, text, key):
        """Encrypt text using DES"""
        if len(key) != 8:
            raise ValueError("DES key must be 8 bytes long")
        
        self.des_key = key
        
        iv = os.urandom(8)
        cipher = Cipher(TripleDES(key), modes.CBC(iv), backend=default_backend())
        encryptor = cipher.encryptor()
        
        padding_length = 8 - (len(text) % 8)
        padded_text = text.encode() + (b' ' * padding_length)
        
        ciphertext = encryptor.update(padded_text) + encryptor.finalize()
        return base64.b64encode(iv + ciphertext).decode()

    def des_decrypt(self, ciphertext, key):
        """Decrypt DES-encrypted text"""
        if len(key) != 8:
            raise ValueError("DES key must be 8 bytes long")
        
        data = base64.b64decode(ciphertext)
        iv = data[:8]
        ciphertext = data[8:]
        
        cipher = Cipher(TripleDES(key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        
        plaintext = decryptor.update(ciphertext) + decryptor.finalize()
        return plaintext.decode().rstrip()

    def rsa_encrypt(self, text):
        """Encrypt text using RSA"""
        if not self.rsa_public_key:
            self.generate_rsa_keys()
        
        ciphertext = self.rsa_public_key.encrypt(
            text.encode(),
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        return base64.b64encode(ciphertext).decode()

    def rsa_decrypt(self, ciphertext):
        """Decrypt RSA-encrypted text"""
        if not self.rsa_private_key:
            raise ValueError("RSA private key not generated")
        
        data = base64.b64decode(ciphertext)
        plaintext = self.rsa_private_key.decrypt(
            data,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        return plaintext.decode()

def main():
    encryptor = TextEncryptor()
    
    while True:
        print("\nText Encryption System")
        print("1. Encrypt")
        print("2. Decrypt")
        print("3. Exit")
        
        choice = input("Select an option (1-3): ")
        
        if choice == '3':
            break
            
        if choice not in ['1', '2']:
            print("Invalid choice!")
            continue
            
        if choice == '1':
            print("\nEncryption Algorithms")
            print("1. AES Encryption")
            print("2. DES Encryption")
            print("3. RSA Encryption")
            algo_choice = input("Select an algorithm (1-3): ")
            
            if algo_choice not in ['1', '2', '3']:
                print("Invalid algorithm choice!")
                continue
                
            text = input("Enter text to encrypt: ")
            
            try:
                if algo_choice in ['1', '2']:
                    key_choice = input("Use system-generated key? (y/n): ").lower()
                    if key_choice not in ['y', 'n']:
                        print("Invalid choice! Please enter 'y' or 'n'.")
                        continue
                    


                    if algo_choice == '1':  # AES
                        if key_choice == 'y':
                            key = os.urandom(32)
                            print("AES Key (base64):", base64.b64encode(key).decode())
                        else:
                            user_key = input("Enter your key (any length or type): ")
                            key = encryptor.derive_key(user_key, 32)
                            print("Derived AES Key (base64):", base64.b64encode(key).decode())
                        encrypted = encryptor.aes_encrypt(text, key)
                        print("Encrypted:", encrypted)
                        
                    elif algo_choice == '2':  # DES
                        if key_choice == 'y':
                            key = os.urandom(8)
                            print("DES Key (base64):", base64.b64encode(key).decode())
                        else:
                            user_key = input("Enter your key (any length or type): ")
                            key = encryptor.derive_key(user_key, 8)
                            print("Derived DES Key (base64):", base64.b64encode(key).decode())
                        encrypted = encryptor.des_encrypt(text, key)
                        print("Encrypted:", encrypted)
                        
                elif algo_choice == '3':  # RSA
                    encrypted = encryptor.rsa_encrypt(text)
                    print("Encrypted:", encrypted)
                    
            except Exception as e:
                print(f"Error: {str(e)}")
                
        elif choice == '2':
            print("\nDecryption Algorithms")
            print("1. AES Decryption")
            print("2. DES Decryption")
            print("3. RSA Decryption")
            algo_choice = input("Select an algorithm (1-3): ")
            
            if algo_choice not in ['1', '2', '3']:
                print("Invalid algorithm choice!")
                continue
                
            try:
                ciphertext = input("Enter ciphertext to decrypt (base64): ")
                
                if algo_choice == '1':  # AES
                    if encryptor.aes_key:
                        key_choice = input("Use the key from last AES encryption? (y/n): ").lower()
                        if key_choice == 'y':
                            key = encryptor.aes_key
                            print("Using stored AES Key (base64):", base64.b64encode(key).decode())
                        else:
                            user_key = input("Enter your key (any length or type): ")
                            key = encryptor.derive_key(user_key, 32)
                            print("Derived AES Key (base64):", base64.b64encode(key).decode())
                    else:
                        user_key = input("Enter your key (any length or type): ")
                        key = encryptor.derive_key(user_key, 32)
                        print("Derived AES Key (base64):", base64.b64encode(key).decode())
                    decrypted = encryptor.aes_decrypt(ciphertext, key)
                    print("Decrypted:", decrypted)
                    
                elif algo_choice == '2':  # DES
                    if encryptor.des_key:
                        key_choice = input("Use the key from last DES encryption? (y/n): ").lower()
                        if key_choice == 'y':
                            key = encryptor.des_key
                            print("Using stored DES Key (base64):", base64.b64encode(key).decode())
                        else:
                            user_key = input("Enter your key (any length or type): ")
                            key = encryptor.derive_key(user_key, 8)
                            print("Derived DES Key (base64):", base64.b64encode(key).decode())
                    else:
                        user_key = input("Enter your key (any length or type): ")
                        key = encryptor.derive_key(user_key, 8)
                        print("Derived DES Key (base64):", base64.b64encode(key).decode())
                    decrypted = encryptor.des_decrypt(ciphertext, key)
                    print("Decrypted:", decrypted)
                    
                elif algo_choice == '3':  # RSA
                    decrypted = encryptor.rsa_decrypt(ciphertext)
                    print("Decrypted:", decrypted)
                    
            except Exception as e:
                print(f"Error: {str(e)}")

if __name__ == "__main__":
    main()