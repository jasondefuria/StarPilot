# Honda EPS file inspection

Run the read-only Z-format RWD inspector with Python 3.

```sh
python3 eps_tools/check_rwd.py path/to/firmware.rwd
```

The inspector reports header firmware IDs, the declared application address and size, the SHA-256 file hash, and the stored and calculated container checksums. A checksum mismatch or malformed file returns exit status 1.

Header IDs describe the update container. A passing container checksum verifies the container's byte sum. Internal firmware integrity and ECU compatibility require separate verification.
