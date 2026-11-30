<p align="center"><img src="arkansys_logo.png" alt="ARKANSYS" width="240" /></p>

# arkansys-sha256-custody-seal
Zero-dependency Python CLI tool for generating and verifying cryptographic `.sig` (`SHA256SUMS.sig`) chain-of-custody manifests across individual files, forensic images, and air-gapped transfer directories.

## Usage
```bash
# Seal a single file (creates artifact.bin.sig)
python3 ark_seal.py seal ./artifact.bin

# Seal an entire directory tree (creates ./bundle/SHA256SUMS.sig)
python3 ark_seal.py seal ./bundle/

# Verify integrity & detect tampering or missing files
python3 ark_seal.py verify ./bundle/
```

## License
MIT License — Copyright (c) 2026 Jesse Baguley / ARKANSYS PTY LTD
