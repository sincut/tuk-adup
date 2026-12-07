# Cek IPOS Lokal v2

Jalankan `python3 cek_ipos.py` dari folder ini. Simpan daftar URL di `brand/<nama-brand>.txt`, satu URL per baris. Script mengecek melalui koneksi lokal dan menulis link aman saja ke `hasil/<nama-brand>.txt`.

Setiap kali script dijalankan, file `.txt` lama di `hasil/` dihapus. File baru muncul saat pengecekan tiap brand selesai. Kalau proses dihentikan, folder hanya berisi hasil brand yang sudah selesai pada run tersebut.

# perintah run 
python3 "cek ipos lokal v2/cek_ipos.py"