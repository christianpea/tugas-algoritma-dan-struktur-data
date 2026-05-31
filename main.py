from dataclasses import dataclass
from collections import deque
from typing import Optional


@dataclass
class Kendaraan:
    plat: str
    jenis: str
    jam_masuk: int
    jam_keluar: Optional[int] = None
    lama_parkir: int = 0
    biaya: int = 0


class SistemParkir:
    TARIF = {
        "motor": 2000,
        "mobil": 5000,
        "truk": 7000
    }

    def __init__(self, kapasitas):
        self.kapasitas = kapasitas

        # Struktur data 1: List
        self.parkiran = []

        # Struktur data 2: Stack
        self.riwayat_keluar = []

        # Struktur data 3: Queue
        self.antrian_masuk = deque()

        # Struktur data 4: Dictionary
        self.index_aktif = {}
        self.index_antrian = {}

        self.total_pendapatan = 0

    def normalisasi_plat(self, plat):
        return plat.strip().upper()

    def hitung_lama_parkir(self, jam_masuk, jam_keluar):
        if jam_keluar == jam_masuk:
            return 1

        if jam_keluar > jam_masuk:
            return jam_keluar - jam_masuk

        return (24 - jam_masuk) + jam_keluar

    def hitung_biaya(self, jenis, lama_parkir):
        tarif = self.TARIF[jenis]
        return tarif * lama_parkir

    def tambah_kendaraan(self, plat, jenis, jam_masuk):
        plat = self.normalisasi_plat(plat)

        if plat in self.index_aktif or plat in self.index_antrian:
            print("Gagal! Plat kendaraan sudah terdaftar.")
            return

        kendaraan = Kendaraan(plat, jenis, jam_masuk)

        if len(self.parkiran) < self.kapasitas:
            self.parkiran.append(kendaraan)
            self.index_aktif[plat] = kendaraan
            print("Kendaraan berhasil masuk ke parkiran.")
        else:
            self.antrian_masuk.append(kendaraan)
            self.index_antrian[plat] = kendaraan
            print("Parkiran penuh. Kendaraan masuk ke antrian.")

    def keluarkan_kendaraan(self, plat, jam_keluar):
        plat = self.normalisasi_plat(plat)

        if plat not in self.index_aktif:
            print("Kendaraan tidak ditemukan di parkiran.")
            return

        kendaraan = self.index_aktif[plat]

        lama_parkir = self.hitung_lama_parkir(kendaraan.jam_masuk, jam_keluar)
        biaya = self.hitung_biaya(kendaraan.jenis, lama_parkir)

        kendaraan.jam_keluar = jam_keluar
        kendaraan.lama_parkir = lama_parkir
        kendaraan.biaya = biaya

        self.parkiran.remove(kendaraan)
        del self.index_aktif[plat]

        # Stack: kendaraan keluar disimpan ke riwayat
        self.riwayat_keluar.append(kendaraan)

        self.total_pendapatan += biaya

        print("\n=== DATA KENDARAAN KELUAR ===")
        print(f"Plat Nomor  : {kendaraan.plat}")
        print(f"Jenis       : {kendaraan.jenis}")
        print(f"Jam Masuk   : {kendaraan.jam_masuk}")
        print(f"Jam Keluar  : {kendaraan.jam_keluar}")
        print(f"Lama Parkir : {kendaraan.lama_parkir} jam")
        print(f"Biaya       : {self.format_rupiah(kendaraan.biaya)}")

        # Jika ada antrian, kendaraan pertama di antrian masuk otomatis
        self.masukkan_dari_antrian(jam_keluar)

    def masukkan_dari_antrian(self, jam_masuk_baru):
        if len(self.antrian_masuk) == 0:
            return

        kendaraan = self.antrian_masuk.popleft()
        del self.index_antrian[kendaraan.plat]

        kendaraan.jam_masuk = jam_masuk_baru

        self.parkiran.append(kendaraan)
        self.index_aktif[kendaraan.plat] = kendaraan

        print("\nAda tempat kosong.")
        print(
            f"Kendaraan dari antrian dengan plat {kendaraan.plat} masuk ke parkiran.")

    def cari_kendaraan(self, plat):
        plat = self.normalisasi_plat(plat)

        if plat in self.index_aktif:
            kendaraan = self.index_aktif[plat]
            print("\nKendaraan ditemukan di parkiran.")
            self.tampilkan_detail_kendaraan(kendaraan)

        elif plat in self.index_antrian:
            kendaraan = self.index_antrian[plat]
            print("\nKendaraan ditemukan di antrian.")
            self.tampilkan_detail_kendaraan(kendaraan)

        else:
            print("Kendaraan tidak ditemukan.")

    def tampilkan_parkiran(self):
        print("\n=== DATA KENDARAAN DI PARKIRAN ===")

        if len(self.parkiran) == 0:
            print("Parkiran masih kosong.")
            return

        for nomor, kendaraan in enumerate(self.parkiran, start=1):
            print(f"\nData ke-{nomor}")
            self.tampilkan_detail_kendaraan(kendaraan)

    def tampilkan_antrian(self):
        print("\n=== DATA ANTRIAN KENDARAAN ===")

        if len(self.antrian_masuk) == 0:
            print("Tidak ada kendaraan dalam antrian.")
            return

        for nomor, kendaraan in enumerate(self.antrian_masuk, start=1):
            print(f"\nAntrian ke-{nomor}")
            self.tampilkan_detail_kendaraan(kendaraan)

    def tampilkan_riwayat_keluar(self):
        print("\n=== RIWAYAT KENDARAAN KELUAR ===")

        if len(self.riwayat_keluar) == 0:
            print("Belum ada kendaraan yang keluar.")
            return

        # Stack ditampilkan dari data terbaru ke data lama
        for nomor, kendaraan in enumerate(reversed(self.riwayat_keluar), start=1):
            print(f"\nRiwayat ke-{nomor}")
            print(f"Plat Nomor  : {kendaraan.plat}")
            print(f"Jenis       : {kendaraan.jenis}")
            print(f"Jam Masuk   : {kendaraan.jam_masuk}")
            print(f"Jam Keluar  : {kendaraan.jam_keluar}")
            print(f"Lama Parkir : {kendaraan.lama_parkir} jam")
            print(f"Biaya       : {self.format_rupiah(kendaraan.biaya)}")

    def tampilkan_kendaraan_terakhir_keluar(self):
        print("\n=== KENDARAAN TERAKHIR KELUAR ===")

        if len(self.riwayat_keluar) == 0:
            print("Belum ada kendaraan yang keluar.")
            return

        # Mengambil elemen paling atas dari stack
        kendaraan = self.riwayat_keluar[-1]

        print(f"Plat Nomor  : {kendaraan.plat}")
        print(f"Jenis       : {kendaraan.jenis}")
        print(f"Jam Masuk   : {kendaraan.jam_masuk}")
        print(f"Jam Keluar  : {kendaraan.jam_keluar}")
        print(f"Lama Parkir : {kendaraan.lama_parkir} jam")
        print(f"Biaya       : {self.format_rupiah(kendaraan.biaya)}")

    def tampilkan_total_pendapatan(self):
        print("\n=== TOTAL PENDAPATAN ===")
        print(f"Total Pendapatan: {self.format_rupiah(self.total_pendapatan)}")

    def tampilkan_detail_kendaraan(self, kendaraan):
        print(f"Plat Nomor : {kendaraan.plat}")
        print(f"Jenis      : {kendaraan.jenis}")
        print(f"Jam Masuk  : {kendaraan.jam_masuk}")

    def format_rupiah(self, angka):
        return f"Rp{angka:,}".replace(",", ".")


def input_jam(pesan):
    while True:
        try:
            jam = int(input(pesan))

            if 0 <= jam <= 23:
                return jam
            else:
                print("Jam harus berada dalam rentang 0 sampai 23.")

        except ValueError:
            print("Input jam harus berupa angka.")


def input_jenis_kendaraan():
    while True:
        print("\nJenis kendaraan:")
        print("1. Motor")
        print("2. Mobil")
        print("3. Truk")

        pilihan = input("Pilih jenis kendaraan: ")

        if pilihan == "1":
            return "motor"
        elif pilihan == "2":
            return "mobil"
        elif pilihan == "3":
            return "truk"
        else:
            print("Pilihan jenis kendaraan tidak valid.")


def tampilkan_menu():
    print("\n===================================")
    print(" SISTEM MANAJEMEN PARKIR OOP")
    print("===================================")
    print("1. Tambah Kendaraan Masuk")
    print("2. Keluarkan Kendaraan")
    print("3. Tampilkan Data Parkiran")
    print("4. Cari Kendaraan")
    print("5. Tampilkan Antrian Kendaraan")
    print("6. Tampilkan Riwayat Kendaraan Keluar")
    print("7. Tampilkan Kendaraan Terakhir Keluar")
    print("8. Tampilkan Total Pendapatan")
    print("9. Keluar Program")
    print("===================================")


def main():
    print("=== PROGRAM SISTEM MANAJEMEN PARKIR ===")

    while True:
        try:
            kapasitas = int(input("Masukkan kapasitas parkiran: "))

            if kapasitas > 0:
                break
            else:
                print("Kapasitas harus lebih dari 0.")

        except ValueError:
            print("Kapasitas harus berupa angka.")

    sistem = SistemParkir(kapasitas)

    while True:
        tampilkan_menu()
        pilihan = input("Pilih menu: ")

        if pilihan == "1":
            plat = input("Masukkan plat nomor: ")
            jenis = input_jenis_kendaraan()
            jam_masuk = input_jam("Masukkan jam masuk 0-23: ")

            sistem.tambah_kendaraan(plat, jenis, jam_masuk)

        elif pilihan == "2":
            plat = input("Masukkan plat nomor kendaraan keluar: ")
            jam_keluar = input_jam("Masukkan jam keluar 0-23: ")

            sistem.keluarkan_kendaraan(plat, jam_keluar)

        elif pilihan == "3":
            sistem.tampilkan_parkiran()

        elif pilihan == "4":
            plat = input("Masukkan plat nomor yang dicari: ")
            sistem.cari_kendaraan(plat)

        elif pilihan == "5":
            sistem.tampilkan_antrian()

        elif pilihan == "6":
            sistem.tampilkan_riwayat_keluar()

        elif pilihan == "7":
            sistem.tampilkan_kendaraan_terakhir_keluar()

        elif pilihan == "8":
            sistem.tampilkan_total_pendapatan()

        elif pilihan == "9":
            print("Program selesai. Terima kasih.")
            break

        else:
            print("Pilihan menu tidak valid.")


if __name__ == "__main__":
    main()
