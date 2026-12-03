"""Encrypt a fixture field, rotate its encryption key, and compare pseudonyms."""

from cryptography.fernet import Fernet, MultiFernet

from project.operations import pseudonym


def main():
    old = Fernet(Fernet.generate_key())
    new = Fernet(Fernet.generate_key())
    ciphertext = old.encrypt(b"synthetic customer field")
    rotated = MultiFernet([new, old]).rotate(ciphertext)
    assert new.decrypt(rotated) == b"synthetic customer field"
    assert ciphertext != rotated
    assert pseudonym("C1", b"demo-key") == pseudonym("C1", b"demo-key")
    assert pseudonym("C1", b"demo-key") != pseudonym("C1", b"rotated-demo-key")
    print("decryption succeeds after rotation; changing the HMAC key changes join keys")


if __name__ == "__main__":
    main()
