# Panduan Instalasi & Menjalankan Simulasi Smart Greenhouse (Python & Tkinter)

Dokumen ini berisi langkah-langkah instalasi paket yang dibutuhkan serta cara menjalankan aplikasi simulasi **Smart Greenhouse Monitoring System** berbasis Python dan Tkinter.

---

## 1. Prasyarat Sistem

Pastikan perangkat Anda sudah terpasang:
- **Python 3.10 atau versi lebih baru**
- **Tkinter** (pustaka GUI standar Python)
- **Matplotlib** (untuk grafik pemantauan *real-time*)

---

## 2. Langkah Instalasi Berdasarkan Sistem Operasi

### A. Windows
1. Unduh dan instal Python dari situs resmi: [https://www.python.org/downloads/](https://www.python.org/downloads/)
2. Saat proses instalasi, **centang opsi `Add Python to PATH`**. (Tkinter sudah otomatis ikut terinstal di Windows).
3. Buka **Command Prompt (CMD)** atau **PowerShell**, lalu instal `matplotlib`:
   ```bash
   pip install matplotlib
   ```

### B. Linux (Arch Linux / Manjaro)
Pada distribusi berbasis Arch Linux, paket GUI `tk` biasanya terpisah dari paket `python`. Jalankan perintah berikut di terminal:
```bash
sudo pacman -S python python-matplotlib tk
```
*(Alternatif menggunakan virtual environment)*:
```bash
sudo pacman -S tk
python -m venv venv
source venv/bin/activate
pip install matplotlib
```

### C. Linux (Ubuntu / Debian)
```bash
sudo apt update
sudo apt install python3 python3-tk python3-matplotlib
```

### D. macOS
1. Instal Python melalui Homebrew atau installer resmi Python:
   ```bash
   brew install python-tk
   pip3 install matplotlib
   ```

---

## 3. Verifikasi Instalasi

Jalankan perintah berikut di terminal untuk memastikan `tkinter` dan `matplotlib` sudah siap digunakan:

```bash
python -c "import tkinter, matplotlib; print('Semua pustaka siap digunakan!')"
```

Jika muncul pesan `Semua pustaka siap digunakan!` tanpa error, lingkungan Anda sudah siap.

---

## 4. Cara Menjalankan Program Simulasi

1. Simpan file kode program dengan nama **`smart_greenhouse_sim.py`** di dalam sebuah folder.
2. Buka terminal/CMD dan arahkan ke folder tempat file disimpan:
   ```bash
   cd path/ke/folder_anda
   ```
3. Jalankan program:
   ```bash
   python smart_greenhouse_sim.py
   ```

---

## 5. Fitur Utama di Dalam Simulasi

- **Data Sensor Real-Time:** Memantau simulasi *Temperature (°C)*, *Air Humidity (%)*, *Soil Moisture (%)*, *Light Intensity (Lux)*, dan *Water Level (%)* lengkap dengan tombol isi ulang tangki air.
- **Skenario Uji Lingkungan:** Ubah kondisi lingkungan pada bagian atas (*Normal*, *Panas Terik*, *Tanah Kering*, atau *Malam / Redup*) untuk menguji respons otomatis sistem tanpa harus menunggu lama.
- **Grafik Pemantauan Real-Time:** Menampilkan kurva perubahan suhu dan kelembapan tanah secara langsung menggunakan `Matplotlib`.
- **Mode Otomatis & Manual:**
  - **Mode Otomatis:** Aktuator (*Pompa Irigasi*, *Kipas Exhaust*, *Mist Maker*, *Lampu Grow Light*, dan *Atap Otomatis*) menyala/mati sendiri berdasarkan **Batas Suhu** dan **Batas Kelembapan** yang Anda atur.
  - **Mode Manual:** Klik tombol aktuator secara langsung untuk menguji efek fisik terhadap sensor (misalnya menyalakan pompa akan menaikkan kelembapan tanah dan mengurangi level air tangki).