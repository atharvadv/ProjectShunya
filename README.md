# ProjectShunya

## 🌏 India's E-Waste Crisis: The Urgent Need

India generates **over 1.75 million tonnes of e-waste annually**. A major roadblock to recycling old laptops and smartphones is the **fear of data breaches**—people worry their private data could be recovered after disposal. As a result, crores worth of IT assets are hoarded in homes and offices, hindering circular economy efforts. 

**ProjectShunya** is our answer—a secure, user-friendly, and verifiable data wiping application to promote responsible device recycling.

---

## 🚀 What is ProjectShunya?

**ProjectShunya** is a cross-platform (Windows, Linux, Android) tool designed to:  
- **Securely wipe all user data** (even in hidden areas like HPA/DCO and SSD sectors)
- **Generate digitally signed, tamper-proof wipe certificates** (PDF & JSON)
- Provide a **one-click, easy-to-use interface** for everyone
- **Work offline** (bootable ISO/USB supported)
- **Enable third-party verification** of wipe status
- Be **scalable and compliant** with NIST SP 800-88 data sanitization standards

---

## ✨ Key Features

| Feature                                 | Description                                                                            |
|------------------------------------------|----------------------------------------------------------------------------------------|
| 🔒 Secure Data Erasure                   | Wipes user data, hidden sectors, SSDs, HPAs, and DCOs                                 |
| 🏆 Tamper-Proof Certificates             | Auto-generates signed PDF/JSON wipe certificates for compliance                        |
| 🖱️ One-Click Interface                   | Designed for non-technical users; minimal steps required                               |
| 📴 Offline Usability                     | Can run as a bootable ISO/USB for maximum privacy                                      |
| ✅ Third-Party Verification               | Anyone can independently verify wipe certificates                                      |
| 🏛️ Standards-Compliant                   | Implements NIST SP 800-88 recommendations                                              |

---

## 📦 Repository Structure

```plaintext
ProjectShunya/
├── docs/                 # Documentation and certificate samples
├── src/                  # Main source code (Python, HTML/CSS/JS)
├── assets/               # Images, logos, UI assets
├── scripts/              # Helper scripts (wiping routines, signing, etc.)
├── bootable/             # Files for bootable ISO/USB creation
├── tests/                # Test cases and sample data
└── README.md             # This file!
```

---

## 🛠️ How to Use

### 1. Download & Install

- **Windows/Linux:** Download the latest release from [Releases](https://github.com/atharvadv/ProjectShunya/releases), and run the installer.
- **Android:** Get the APK from [Releases](https://github.com/atharvadv/ProjectShunya/releases) and sideload it.
- **Bootable:** Burn the ISO (from `bootable/`) to a USB stick and boot your device.

### 2. One-Click Wipe

1. **Plug in your device or media** (if wiping external storage).
2. **Launch ProjectShunya.**
3. **Click "Start Secure Wipe"**—the tool will automatically detect all storage and prompt for confirmation.
4. **Wait for completion.**
5. **Receive your signed wipe certificate** (download as PDF/JSON).

### 3. Verify or Share Certificates

- Share the certificate with recyclers, auditors, or organizations.
- Use our [Verifier Tool](docs/verifier.md) or online verification portal (coming soon) to confirm authenticity.

---

## 🎮 Interactive Elements

- **🔘 Live Demo UI**: [Try the Interface (mockup)](https://atharvadv.github.io/ProjectShunya/demo)
- **📝 Certificate Verifier**: [Upload and verify a certificate](https://atharvadv.github.io/ProjectShunya/verify)
- **📚 Docs**: [User Guide](docs/user-guide.md) | [Developer Docs](docs/dev-guide.md)
- **💬 Community Forum**: [Discussions](https://github.com/atharvadv/ProjectShunya/discussions)

---

## 💡 Why ProjectShunya?

- 🛡️ **Protects your privacy** while enabling safe disposal of devices
- ♻️ **Boosts e-waste recycling** and supports India's circular economy
- 📋 **Meets audit needs** for organizations and recyclers
- 🆓 **Free and open-source**

---

## 👩‍💻 Contributing

We welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md) for how to get started.

---

## 📄 License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgements

ProjectShunya is inspired by the urgent need for safe, scalable e-waste management in India and worldwide. Special thanks to the open-source community and all contributors!

---

> **Have feedback or feature requests?** Open an [issue](https://github.com/atharvadv/ProjectShunya/issues) or join our [Discussions](https://github.com/atharvadv/ProjectShunya/discussions)!

---
