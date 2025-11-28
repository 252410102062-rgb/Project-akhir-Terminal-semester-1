import psycopg2
from psycopg2 import Error
from datetime import datetime
import os
from tabulate import tabulate 



def connect_database():
    try:
        connection = psycopg2.connect(
            user= 'postgres',
            password= 'gymtio2402',
            host= '127.0.0.1',
            port= '5432',
            database= 'ikan hias project'
        )
        return connection
    except (Exception, Error) as error:
        print("error")
        return None
    


def menu_utama():
    conn = connect_database()
    if not conn:
        return

    cursor = conn.cursor()

    while True:
        os.system('cls')
        print("""
              

░██       ░██ ░██████████ ░██           ░██████    ░██████   ░███     ░███ ░██████████    ░██████████  ░██████        ░██████   ░██████░█████████  ░██████░██████████
░██       ░██ ░██         ░██          ░██   ░██  ░██   ░██  ░████   ░████ ░██                ░██     ░██   ░██      ░██   ░██    ░██  ░██     ░██   ░██      ░██    
░██  ░██  ░██ ░██         ░██         ░██        ░██     ░██ ░██░██ ░██░██ ░██                ░██    ░██     ░██    ░██           ░██  ░██     ░██   ░██      ░██    
░██ ░████ ░██ ░█████████  ░██         ░██        ░██     ░██ ░██ ░████ ░██ ░█████████         ░██    ░██     ░██     ░████████    ░██  ░█████████    ░██      ░██    
░██░██ ░██░██ ░██         ░██         ░██        ░██     ░██ ░██  ░██  ░██ ░██                ░██    ░██     ░██            ░██   ░██  ░██           ░██      ░██    
░████   ░████ ░██         ░██          ░██   ░██  ░██   ░██  ░██       ░██ ░██                ░██     ░██   ░██      ░██   ░██    ░██  ░██           ░██      ░██    
░███     ░███ ░██████████ ░██████████   ░██████    ░██████   ░██       ░██ ░██████████        ░██      ░██████        ░██████   ░██████░██         ░██████    ░██    
        """)
        print("\n=== Menu Login ===")
        print("1. Buat Akun Baru (Register Pelanggan)")
        print("2. Login")
        print("3. Keluar")
        pilihan = input("Pilih opsi (1/2/3): ")

        if pilihan == '1':
            if registrasi_pengguna(cursor):
                conn.commit()  # Simpan perubahan ke database
        elif pilihan == '2':
            result = login_pengguna(cursor)
            if result:
                id_pengguna, role = result  
                # Masuk ke menu berdasarkan role
                break  # Atau lanjutkan loop jika ingin login ulang
        elif pilihan == '3':
            print("Keluar dari program.")
            break   
        else:
            print("Pilihan tidak valid!")


def registrasi_pengguna(cursor):
    while True:
        username = input("Buat username yang di inginkan: ")
        password = input("Buat password: ")
        email = input("Masukkan email anda: ")
        no_telpon = input("Masukkan nomor anda: ")
        alamat = input("Masukkan alamatmu: ")
        nama = input("Nama lengkapmu: ")


        if not nama or not username or not email or not no_telpon or not alamat or not password:
            print("Semua field harus diisi!")
            continue
        if len(password) < 8:
            print("Password minimal 8 karakter!")
            continue

        cursor.execute("SELECT id_pengguna FROM pengguna WHERE username = %s", (username,))
        existing_user = cursor.fetchone()
        if existing_user:
            print("Username anda sudah tesedia.")
            continue
        
        created_at = datetime.now()
        cursor.execute("INSERT INTO pengguna (username, password, email, no_telpon, alamat, nama, user_role_id_role) VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING id_pengguna", 
                    (username, password, email, no_telpon, alamat, nama, 4))
        id_pengguna = cursor.fetchone()[0]

        cursor.execute("INSERT INTO keranjang (pengguna_id_pengguna) VALUES (%s)", (id_pengguna,))

        cursor.connection.commit()

        print("\n Akun Anda berhasil dibuat!")
        print(f"Username: {username}")
        print(f"Silakan login untuk melanjutkan.")
        input("\nTekan Enter untuk kembali ke menu...")
        break

    return True


def login_pengguna(cursor):
    while True:
        username = input("masukkan Username Anda: ")
        password = input("Masukkan password anda: ")

        cursor.execute("""SELECT p.id_pengguna, ur.nama_role 
            FROM pengguna p 
            JOIN user_role ur ON p.user_role_id_role = ur.id_role 
            WHERE p.username = %s AND p.password = %s
        """, (username, password))
        pengguna = cursor.fetchone()
        if not pengguna:
            print("Username atau password anda salah!")
            continue
        
        id_pengguna, role = pengguna

        print(f"Login berhasil!, Selamat dattang, {username}. Sebagai {role}")
        input("enter untuk melanjutkan...")
        # Perkondisian berdasarkan role untuk akses fitur
        if role == 'Pelanggan':
            menu_pelanggan(cursor, id_pengguna, role)
        elif role == 'Admin':   
            fitur_admin(cursor,id_pengguna, role)
        elif role == 'Teknisi':
            fitur_teknisi(cursor, id_pengguna, role)
        elif role == 'Ceo':
            fitur_ceo(cursor,id_pengguna, role)
        else:
            print("Role tidak dikenali!")
            continue
        
        return None 


def menu_pelanggan(cursor, id_pengguna, role):
    while True:
        os.system('cls')
        print("=================================")
        print(f"n\=== menu pelanggan {id_pengguna} ===")
        print("=================================")
        print("1. Menu Ikan")
        print("2. Menu Keranjang")
        print("3. Transaksi")
        print("4. Melihat Bukti Pembayaran")
        print("5. Melihat Status Pengiriman")
        print("6. Menu profil")
        print("7. Logout")
        pilihan = input("Pilih opsi: ")

        if pilihan == '1':
            Menu_ikan(cursor)
            input("tekkan enter untuk kembali")
        elif pilihan == '2':
            Menu_Keranjang(cursor, id_pengguna)
        elif pilihan == '3':
            Transaksi(cursor, id_pengguna)
            input("enter untuk kembali")
        elif pilihan == '4':
            Bukti_pembayaran(cursor, id_pengguna)
            input("enter untuk kembali")
        elif pilihan == '5':
            lihat_Status_pengiriman(cursor, id_pengguna)
            input("enter untuk kembali")
        elif pilihan == '6':
            menu_profil(cursor, id_pengguna)
        elif pilihan == '7':
            print("Anda telah keluar")
            break
        else:
            print("Pilihan tidak valid!") 

def Menu_ikan(cursor):
    os.system('cls')
    cursor.execute("""
        SELECT ikan.id_ikan, jenis_ikan.nama_ikan AS jenis_ikan, ikan.nama_ikan, ikan.warna, ikan.ukuran, ikan.harga, ikan.stok, ikan.deskripsi 
        FROM ikan 
        JOIN jenis_ikan ON ikan.jenis_ikan_id_jenis_ikan = jenis_ikan.id_jenis_ikan
    """)
    list_ikan = cursor.fetchall()
    if list_ikan: 
        print("\nDaftar Ikan Hias:")
        print(tabulate(list_ikan, headers=['id_ikan', 'jenis ikan', 'nama ikan', 'warna', 'ukuran', 'Harga', 'Stok', 'Deskripsi'], tablefmt='grid'))

        cursor.execute("SELECT nama_ikan FROM ikan WHERE stok > 50 ORDER BY harga ASC LIMIT 3")
        rekomendasi = cursor.fetchall()
        if rekomendasi:
            print("\nRekomendasi Ikan:")
            for rec in rekomendasi:
                print(f"- {rec[0]}")
    else:
        print("ikan tidak tersedia")

def Menu_Keranjang(cursor, id_pengguna):
    Menu_ikan(cursor)
    id_ikan = input("Masukkan id ikan yang ingin dibeli: ")
    jumlah = int(input("Masukkan Jumlah Ikan: "))

    cursor.execute("SELECT harga, stok FROM ikan WHERE id_ikan = %s", (id_ikan))
    ikan = cursor.fetchone()
    if not ikan:
        print("Ikan tidak tersedia")
        return
    harga, stok = ikan
    if jumlah > stok:
        print("Stok tidak cukup.")
        return
    

    cursor.execute("SELECT id_keranjang FROM keranjang WHERE pengguna_id_pengguna = %s", (id_pengguna,))
    keranjang = cursor.fetchone()
    if not keranjang:
        cursor.execute("INSERT INTO keranjang(pengguna_id_pengguna) VALUES (%s) RETURNING id_keranjang", (id_pengguna,))
        id_keranjang = cursor.fetchone()[0]
    else:
        id_keranjang = keranjang[0]

    cursor.execute("SELECT jumlah_ikan FROM item_keranjang WHERE keranjang_id_keranjang = %s AND ikan_id_ikan = %s", (id_keranjang, id_ikan))
    existing_item = cursor.fetchone()
    if existing_item:
        # Jika sudah ada, update jumlah
        new_jumlah = existing_item[0] + jumlah
        cursor.execute("UPDATE item_keranjang SET jumlah_ikan = %s WHERE keranjang_id_keranjang = %s AND ikan_id_ikan = %s", (new_jumlah, id_keranjang, id_ikan))
        print("Jumlah ikan di keranjang berhasil ditambah!")
    else:
        cursor.execute("""
        INSERT INTO item_keranjang (jumlah_ikan, harga_satuan, keranjang_id_keranjang, ikan_id_ikan)
        VALUES (%s, %s, %s, %s)
    """, (jumlah, harga, id_keranjang, id_ikan))
    print("item berhasil ditambahkan ke keranjang!")
    
    print("1. lanjut transkasi")
    print("2. Kembali")
    lanjutan = input("Pilih opsi: ")

    if lanjutan == '1':
        Transaksi(cursor, id_pengguna)
    elif lanjutan == '2':
        return
    else:
        print("pilihan tidak valid")

def Transaksi(cursor, id_pengguna):
    os.system('cls')
    cursor.execute("""
        SELECT i.nama_ikan, ik.jumlah_ikan, ik.harga_satuan, (ik.jumlah_ikan * ik.harga_satuan) as subtotal
        FROM item_keranjang ik
        JOIN ikan i ON ik.ikan_id_ikan = i.id_ikan
        JOIN keranjang k ON ik.keranjang_id_keranjang = k.id_keranjang
        WHERE k.pengguna_id_pengguna = %s
    """, (id_pengguna,))
    items = cursor.fetchall()
    if not items:
        print("keranjang kosong")
        return
    

    total = sum(item[3] for item in items)
    print(f"Total Pembelian: {total}")
    alamat = input("Masukkan alamat pengiriman")
    catatan = input("Masukkan catatan")
    metode = input("Pilih metode pembayaran Bank BCA atau Gopay: ")
    metode_id = {'1':1, '2':2, '3':3}.get(metode)
    if not metode_id:
        print("Metode tidak valid.")
        return
    

    cursor.execute("""
        INSERT INTO pesanan (alamat_pengiriman, total_pesanan, catatan, pengguna_id_pengguna) 
        VALUES (%s, %s, %s, %s) RETURNING id_pesanan
    """, (alamat, total, catatan, id_pengguna))
    id_pesanan = cursor.fetchone()[0]

# Pindah item dari keranjang ke item_pesanan
    cursor.execute("""
        INSERT INTO item_pesanan (jumlah_ikan, harga_satuan, pesanan_id_pesanan, ikan_id_ikan)
        SELECT jumlah_ikan, harga_satuan, %s, ikan_id_ikan FROM item_keranjang 
        WHERE keranjang_id_keranjang = (SELECT id_keranjang FROM keranjang WHERE pengguna_id_pengguna = %s)
    """, (id_pesanan, id_pengguna))

 # Buat transaksi
    no_transaksi = f"TXN{id_pesanan}{datetime.now().strftime('%Y%m%d%H%M%S')}"
    cursor.execute("""
        INSERT INTO transaksi (jumlah_dibayar, pengguna_id_pengguna, pesanan_id_pesanan, metode_pembayaran_id_metode, no_transaksi) 
        VALUES (%s, %s, %s, %s, %s)
    """, (total, id_pengguna, id_pesanan, metode_id, no_transaksi))

    # Kosongkan keranjang
    cursor.execute("DELETE FROM item_keranjang WHERE keranjang_id_keranjang = (SELECT id_keranjang FROM keranjang WHERE pengguna_id_pengguna = %s)", (id_pengguna,))
    print(f"Pembayaran berhasil! No Transaksi: {no_transaksi}")




def Bukti_pembayaran(cursor, id_pengguna):
    os.system('cls')

    cursor.execute("""
        SELECT t.no_transaksi, t.jumlah_dibayar, mp.nama_metode, p.alamat_pengiriman, p.catatan, p.status_pesanan
        FROM transaksi t
        JOIN metode_pembayaran mp ON t.metode_pembayaran_id_metode = mp.id_metode
        JOIN pesanan p ON t.pesanan_id_pesanan = p.id_pesanan
        WHERE t.pengguna_id_pengguna = %s
    """, (id_pengguna,))
    list_transaksi = cursor.fetchall()
    if list_transaksi:
        print("\nBukti Pembayaran dan Pembelian:")
        print(tabulate(list_transaksi, headers=['No transaksi', 'Jumlah dibayar', 'Metode', 'Alamat Pengiriman', 'catatan', 'Status' ], tablefmt='grid'))
    else:
        print("Tidak ada transaksi.")


def lihat_Status_pengiriman(cursor, id_pengguna):
    os.system('cls')
    cursor.execute("SELECT id_pesanan, alamat_pengiriman, status_pesanan FROM pesanan WHERE pengguna_id_pengguna = %s", (id_pengguna,))
    list_pesanan = cursor.fetchall()
    if list_pesanan:
        print("\nStatus Pengiriman:")
        print(tabulate(list_pesanan, headers=['ID Pesanan', 'Alamat', 'Status'], tablefmt='grid'))
    else:
        print("Tidak ada pesanan.")




def fitur_admin(cursor, id_pengguna, role):
    while True:
        os.system('cls')
        print(f"\n=== Menu Admin (ID: {id_pengguna}) ===")
        print("1. Kelola Stok Ikan")
        print("2. Kelola Harga Ikan")
        print("3. Konfirmasi Pesanan")
        print("4. Lihat Status Pengiriman")
        print("5. Buat Laporan Penjualan")
        print("6. Lihat Inputan teknisi")
        print("7. Lihat Data Pengguna")  
        print("8. Menu profil")
        print("9. Logout ke Menu Utama")
        pilihan = input("Pilih opsi (1-9): ")

        if pilihan == '1':
            kelola_stok_ikan(cursor)
            input("enter untuk kembali")
        elif pilihan == '2':
            kelola_harga_ikan(cursor)
            input("enter untuk kembali")
        elif pilihan == '3':
            konfirmasi_pesanan(cursor)
            input("enter untuk kembali")
        elif pilihan == '4':
            lihat_status_pengiriman_admin(cursor)
            input("enter untuk kembali")
        elif pilihan == '5':
            buat_laporan_penjualan(cursor)
            input("enter untuk kembali")
        elif pilihan == '6':
            lihat_baruan_teknisi(cursor)
            input("enter untuk kembali")
        elif pilihan == '7':
            lihat_data_pengguna(cursor)
            input("enter untuk kembali")  
        elif pilihan == '8':
            menu_profil(cursor, id_pengguna)
        elif pilihan == '9':
            print("Logout berhasil. Kembali ke Menu Utama.")
            break
        else:
            print("Pilihan tidak valid!")    

def kelola_stok_ikan(cursor):
    while True:
        os.system('cls')
        print("\n=== Kelola Stok Ikan ===")
        print("1. Tambah Stok")
        print("2. Kurangi Stok")
        print("3. Tambah Ikan")
        print("4. Hapus Ikan")
        print("5. Kembali")
        pilihan = input("Pilih opsi (1-5): ")
    
        if pilihan == '1':
            cursor.execute("""
                SELECT ikan.id_ikan, jenis_ikan.nama_ikan AS jenis_ikan, ikan.nama_ikan, ikan.warna, ikan.ukuran, ikan.harga, ikan.stok, ikan.deskripsi 
                FROM ikan 
                JOIN jenis_ikan ON ikan.jenis_ikan_id_jenis_ikan = jenis_ikan.id_jenis_ikan
            """)
            list_ikan = cursor.fetchall()
            if list_ikan: 
                print(tabulate(list_ikan, headers=['id_ikan', 'jenis ikan', 'nama ikan', 'warna', 'ukuran', 'Harga', 'Stok', 'Deskripsi'], tablefmt='grid'))

            id_ikan = input("Masukkan ID Ikan: ")
            tambah_stock = int(input("Masukkan jumlah stock tambahan: "))
            cursor.execute("UPDATE ikan SET stok = stok + %s WHERE id_ikan = %s", (tambah_stock, id_ikan))
            print("stock berhasil ditambahkan")
        elif pilihan == '2':

            id_ikan = input("Masukkan ID Ikan: ")
            kurangi = int(input("Masukkan jumlah kurangi: "))
            cursor.execute("SELECT stok FROM ikan WHERE id_ikan = %s", (id_ikan,))
            stock = cursor.fetchone()
            if stock and stock[0] - kurangi >= 0: 
                cursor.execute("UPDATE ikan SET stok = stok - %s WHERE id_ikan = %s", (kurangi, id_ikan))
                print("Stok berhasil dikurangi.")
            else:
                print("Stok tidak cukup atau ikan tidak ditemukan.")
        elif pilihan == '3': 
            nama_ikan = input("Masukkan nama ikan: ")
            jenis_ikan_nama = input("Masukkan jenis ikan: ")
            warna = input("Masukkan warna: ")
            ukuran = input("Masukkan ukuran: ")
            harga = int(input("Masukkan harga: "))
            stok = int(input("Masukkan stok awal: "))
            deskripsi = input("Masukkan deskripsi: ")
            link_gambar = input("Masukkan link gambar: ")
            # Cek atau tambah jenis_ikan
            cursor.execute("SELECT id_jenis_ikan FROM jenis_ikan WHERE nama_ikan = %s", (jenis_ikan_nama,))
            jenis = cursor.fetchone()
            if not jenis:
                cursor.execute("INSERT INTO jenis_ikan (nama_ikan) VALUES (%s) RETURNING id_jenis_ikan", (jenis_ikan_nama,))
                id_jenis_ikan = cursor.fetchone()[0]
                cursor.connection.commit()
                print(f"Jenis ikan '{jenis_ikan_nama}' berhasil ditambah.")
            else:
                id_jenis_ikan = jenis[0]
            # Insert ikan baru
            cursor.execute("""
                INSERT INTO ikan (nama_ikan, jenis_ikan_id_jenis_ikan, warna, ukuran, harga, stok, deskripsi, link_gambar) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (nama_ikan, id_jenis_ikan, warna, ukuran, harga, stok, deskripsi, link_gambar))
            cursor.connection.commit()
            print("Ikan baru berhasil ditambah.")
        elif pilihan == '4':
            # Tampilkan daftar ikan
            cursor.execute("SELECT id_ikan, nama_ikan, stok FROM ikan ORDER BY id_ikan")
            ikan_list = cursor.fetchall()
            
            if not ikan_list:
                print("Tidak ada ikan di database.")
                input("\nTekan Enter untuk kembali...")
                continue
            
            print("\n--- Daftar Ikan ---")
            print(tabulate(ikan_list, headers=['ID', 'Nama Ikan', 'Stok'], tablefmt='grid'))
            
            id_ikan = input("\nMasukkan ID Ikan yang ingin dihapus: ")
            
            # Cek apakah ID ikan ada
            cursor.execute("SELECT nama_ikan FROM ikan WHERE id_ikan = %s", (id_ikan,))
            ikan_data = cursor.fetchone()
            
            if not ikan_data:
                print(f"❌ Ikan dengan ID {id_ikan} tidak ditemukan.")
                input("\nTekan Enter untuk kembali...")
                continue
            
            # Konfirmasi hapus
            print(f"\n Anda akan menghapus: {ikan_data[0]} (ID: {id_ikan})")
            konfirmasi = input("Yakin ingin menghapus? (Ya/Tidak): ").strip().lower()
            
            if konfirmasi == 'ya':
                try:
                    # Hapus dari database
                    cursor.execute("DELETE FROM ikan WHERE id_ikan = %s", (id_ikan,))
                    
                    
                    cursor.connection.commit()
                    
                    print(f" Ikan '{ikan_data[0]}' berhasil dihapus dari database!")
                except Exception as e:
                    cursor.connection.rollback()
                    print(f" Error saat menghapus: {e}")
            else:
                print("Penghapusan dibatalkan.")
            
        elif pilihan == '5':
            break
        else:
            print("Pilihan tidak valid!")
        input("enter untuk kembali")

def kelola_harga_ikan(cursor):
    while True:
        os.system('cls')
        print("\n=== Kelola Harga Ikan ===")
        print("1. Update Harga")
        print("2. Kembali")
        pilihan = input("Pilih opsi (1-2): ")

        if pilihan  == '1':
            id_ikan = input("Masukkan ID Ikan: ")
            new_harga = int(input("Masukkan harga baru: "))
            if new_harga >= 0:
                cursor.execute("UPDATE ikan SET harga = %s WHERE id_ikan = %s", (new_harga, id_ikan))
                print("Harga berhasil diupdate.")
            else:
                print("Harga tidak boleh negatif.")
        elif pilihan == '2':
            break
        else:
            print("Pilihan tidak valid!")


def konfirmasi_pesanan(cursor):
    os.system('cls')
    # Tampilkan pesanan yang belum diterima pelanggan
    cursor.execute("""
        SELECT p.id_pesanan, pg.nama, p.total_pesanan, p.catatan, p.status_pesanan, p.tanggal_pesanan
        FROM pesanan p
        JOIN pengguna pg ON p.pengguna_id_pengguna = pg.id_pengguna
        WHERE p.status_pesanan IN ('Pending', 'Dikonfirmasi', 'Dikirim')
        ORDER BY p.tanggal_pesanan DESC
    """)
    pesanan_list = cursor.fetchall()
    
    if not pesanan_list:
        print(" Tidak ada pesanan yang perlu dikonfirmasi.")
        input("\nTekan Enter untuk kembali...")
        return

    print("\n=== Daftar Pesanan ===")
    print(tabulate(pesanan_list, 
                headers=['ID Pesanan', 'Nama Pelanggan', 'Total', 'Catatan', 'Status', 'Tanggal'], tablefmt='grid'))

    id_pesanan = input("\nMasukkan ID Pesanan untuk update status: ")
    
    # Cek pesanan
    cursor.execute("SELECT status_pesanan FROM pesanan WHERE id_pesanan = %s", (id_pesanan,))
    pesanan_data = cursor.fetchone()
    
    if not pesanan_data:
        print(f"❌ Pesanan ID {id_pesanan} tidak ditemukan.")
        input("\nTekan Enter untuk kembali...")
        return
    
    status_sekarang = pesanan_data[0]
    print(f"\n Status saat ini: {status_sekarang}")
    
    # Pilih status baru
    print("\n=== Pilih Status Baru ===")
    print("1. Dikonfirmasi (Admin menerima pesanan)")
    print("2. Dikirim (Pesanan dalam pengiriman)")
    print("3. Diterima (Pelanggan sudah terima)")
    new_status_baru = input("Pilih status baru (1/2/3): ")
    
    status_map = {
        '1': 'Dikonfirmasi',
        '2': 'Dikirim',
        '3': 'Diterima'
    }
    
    new_status = status_map.get(new_status_baru)
    
    if not new_status:
        print("Status tidak valid.")
        input("\nTekan Enter untuk kembali...")
        return
    
    # KURANGI STOK HANYA SAAT STATUS BERUBAH KE "DIKONFIRMASI"
    if new_status == 'Dikonfirmasi' and status_sekarang == 'Pending':
        # Kurangi stok ikan berdasarkan item pesanan
        cursor.execute("""
            UPDATE ikan 
            SET stok = stok - ip.jumlah_ikan,
                waktu_update = CURRENT_TIMESTAMP
            FROM item_pesanan ip
            WHERE ikan.id_ikan = ip.ikan_id_ikan 
            AND ip.pesanan_id_pesanan = %s
        """, (id_pesanan,))
        
        print("\n Stok ikan berhasil dikurangi!")
    
    # Update status pesanan
    cursor.execute("""
        UPDATE pesanan 
        SET status_pesanan = %s, waktu_update = CURRENT_TIMESTAMP 
        WHERE id_pesanan = %s
    """, (new_status, id_pesanan))
    
    #  COMMIT perubahan
    cursor.connection.commit()
    
    print(f"\n Status pesanan berhasil diupdate menjadi '{new_status}'!")
    input("\nTekan Enter untuk kembali...")

def lihat_status_pengiriman_admin(cursor):
    os.system('cls')
    cursor.execute("SELECT id_pesanan, pengguna_id_pengguna, alamat_pengiriman, status_pesanan FROM pesanan")
    pesanan_list = cursor.fetchall()
    if pesanan_list:
        print("\nStatus Pengiriman Semua Pesanan:")
        print(tabulate(pesanan_list, headers=['ID Pesanan', 'ID Pengguna', 'Alamat', 'Status'], tablefmt='grid'))
    else:
        print("Tidak ada pesanan.")

def buat_laporan_penjualan(cursor):
    os.system('cls')
    bulan = input("Masukkan bulan (MM): ")
    tahun = input("Masukkan tahun (YYYY): ")
    cursor.execute("""
        SELECT t.no_transaksi, p.nama, t.jumlah_dibayar, t.tanggal_transaksi
        FROM transaksi t
        JOIN pengguna p ON t.pengguna_id_pengguna = p.id_pengguna
        WHERE EXTRACT(MONTH FROM t.tanggal_transaksi) = %s AND EXTRACT(YEAR FROM t.tanggal_transaksi) = %s
    """, (bulan, tahun))
    list_transaksi = cursor.fetchall()
    if list_transaksi:
        total_penjualan = sum(t[2] for t in list_transaksi)
        print(f"\nTotal Penjualan Bulan {bulan}/{tahun}: {total_penjualan}")
        print("\nDaftar Transaksi:")
        print(tabulate(list_transaksi, headers=['No Transaksi', 'Nama Pelanggan', 'Jumlah Dibayar', 'Tanggal'], tablefmt='grid'))
    else:
        print("Tidak ada transaksi di bulan tersebut.")
        


def lihat_baruan_teknisi(cursor):
    os.system('cls')
    if pending_stok_updates:
        print("\nInputan Tambahan Stok dari Teknisi:")
        data = []
        for item in pending_stok_updates:
            
            result_ikan = cursor.execute("SELECT nama_ikan FROM ikan WHERE id_ikan = %s", (item['id_ikan'],))
            result_ikan = cursor.fetchone()  # Ambil hasil
            nama_ikan = result_ikan[0] if result_ikan else "Tidak ditemukan"
            
            result_teknisi = cursor.execute("SELECT nama FROM pengguna WHERE id_pengguna = %s", (item['id_teknisi'],))
            result_teknisi = cursor.fetchone()  # Ambil hasil
            nama_teknisi = result_teknisi[0] if result_teknisi else "Tidak ditemukan"
            
            data.append([item['id_ikan'], nama_ikan, item['tambah_siap_jual'], nama_teknisi, item['tanggal']])
        print(tabulate(data, headers=['ID Ikan', 'Nama Ikan', 'Tambah Siap Jual', 'Nama Teknisi', 'Tanggal'], tablefmt='grid'))
    else:
        print("Tidak ada inputan tambahan stok dari teknisi.")


def fitur_teknisi(cursor, id_pengguna, role):
    while True:
        os.system('cls')
        print(f"\n=== Menu Teknisi (ID: {id_pengguna}) ===")
        print("1. Menginput Data Pemeliharaan")
        print("2. Logout ke Menu Utama")
        pilihan = input("Pilih opsi (1-2): ")

        if pilihan == '1':
            input_data_pemeliharaan(cursor, id_pengguna)
        elif pilihan == '2':
            print("Logout berhasil. Kembali ke menun utama.")
            break
        else:
            print("Pilihan tidak valid!")

pending_stok_updates = []
def input_data_pemeliharaan(cursor, id_pengguna):
    while True:
        print("\n=== Input Data Pemeliharaan ===")
        print("1. Tambah Data Pemeliharaan Baru")
        print("2. Update Data Pemeliharaan")
        print("3. Lihat Data Pemeliharaan")
        print("4. Hapus Data Pemeliharaan")
        print("5. Menu profil")
        print("6. Kembali")
        pilihan = input("Pilih opsi (1-5): ")

        if pilihan in ['1', '2', '3', '4']:
            os.system('cls')
        if pilihan == '1':
            tanggal = input("Masukkan tanggal monitoring (YYYY-MM-DD): ")
            try:
                datetime.strptime(tanggal, '%Y-%m-%d')
            except:
                print("Format tanggal salah (YYYY-MM-DD).")
                break

            suhu_air = float(input("Masukkan suhur air (°C): "))
            if not (24 <=  suhu_air <= 28):
                print("Suhu air normalnya antara 24-28°C.")
                continue

            ph_air = float(input("Masukkan pH air: "))
            if not (6.5 <= ph_air <= 7.5):
                print("pH air normalnya antara 6.5-7.5.")
                continue

            kondisi_ikan = input("Masukkan kondisi ikan (Sehat/Sakit): ")
            if kondisi_ikan not in ['Sehat', 'Sakit']:
                print("Kondisi ikan harus 'Sehat' atau 'Sakit'.")
                continue

            catatan = input("Masukkan catatan: ")
            id_ikan = input("Masukkan ID Ikan: ")
            cursor.execute("SELECT id_ikan FROM ikan WHERE id_ikan = %s", (id_ikan,))
            if not cursor.fetchone():
                print("ID Ikan tidak ditemukan.")
                continue


            # ambil ikan siap jual yang ada di stock ikan pada admin
            cursor.execute("SELECT stok FROM ikan WHERE id_ikan = %s", (id_ikan,))
            stok_ikan = cursor.fetchone()[0]
            print(f"Jumlah ikan siap jual saat ini (dari stok): {stok_ikan}")


            tambah_siap_jual = int(input("Masukkan jumlah tambahan ikan siap jual: "))
            if tambah_siap_jual > 0:
                print(f"Jumlah ikan siap jual baru: {stok_ikan + tambah_siap_jual}")
                print("Data ini akan diberikan ke admin untuk update stok.")
            # untuk admin bisa melihat inputan teknisi
            pending_stok_updates.append({
                'id_ikan': id_ikan,
                'tambah_siap_jual': tambah_siap_jual,
                'id_teknisi': id_pengguna,
                'tanggal': tanggal
            })


            status_makan = input("Apakah ikan sudah diberi makan hari ini? (Ya/Tidak): ")
            if status_makan not in ['Ya', 'Tidak']:
                print("Status makan harus 'Ya' atau 'Tidak'.")
                continue


            # Cek jika sudah ada data untuk tanggal dan ikan yang sama
            cursor.execute("""SELECT id_monitoring FROM monitoring 
                    WHERE tanggal_monitoring = %s AND 
                    ikan_id_ikan = %s""", (tanggal, id_ikan))
            if cursor.fetchone():
                print("Data pemeliharaan untuk tanggal dan ikan ini sudah ada. Gunakan update.")
                continue

            cursor.execute("""
                INSERT INTO monitoring (tanggal_monitoring, suhu_air, ph_air, kondisi_ikan, catatan, pengguna_id_pengguna, ikan_id_ikan) 
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (tanggal, suhu_air, ph_air, kondisi_ikan, catatan, id_pengguna, id_ikan))
            print("Data pemeliharaan berhasil ditambah.")

        elif pilihan == '2':

            cursor.execute("""
                    SELECT m.id_monitoring, m.tanggal_monitoring, m.suhu_air, m.ph_air, 
                    m.kondisi_ikan, m.catatan, i.nama_ikan
                    FROM monitoring m
                    JOIN ikan i ON m.ikan_id_ikan = i.id_ikan
                    WHERE m.pengguna_id_pengguna = %s
                    ORDER BY m.id_monitoring
                """, (id_pengguna,))
            data_list = cursor.fetchall()
    
            if not data_list:
                print("\n Tidak ada data pemeliharaan untuk diupdate.")
                input("Tekan Enter untuk kembali...")
                continue

            print("\n=== Data Pemeliharaan Anda ===")
            print(tabulate(data_list, 
                    headers=['ID', 'Tanggal', 'Suhu (°C)', 'pH', 'Kondisi', 'Catatan', 'Nama Ikan'], 
                    tablefmt='grid'))
            id_monitoring = input("\n📝 Masukkan ID Monitoring yang ingin diupdate: ")
    
    # Cek apakah data ada 
            cursor.execute("""
                    SELECT m.tanggal_monitoring, m.suhu_air, m.ph_air, m.kondisi_ikan, m.catatan, i.nama_ikan
                    FROM monitoring m
                    JOIN ikan i ON m.ikan_id_ikan = i.id_ikan
                    WHERE m.id_monitoring = %s AND m.pengguna_id_pengguna = %s
                """, (id_monitoring, id_pengguna))
    
            data_lama = cursor.fetchone()

            if not data_lama:
                print("Data tidak ditemukan atau bukan milik Anda.")
                input("Tekan Enter untuk kembali...")
                continue

            tanggal_lama, suhu_lama, ph_lama, kondisi_lama, catatan_lama, nama_ikan = data_lama
            print(f"\n--- Data Saat Ini ---")
            print(f"Ikan: {nama_ikan}")
            print(f"Tanggal: {tanggal_lama}")
            print(f"Suhu Air: {suhu_lama}°C")
            print(f"pH Air: {ph_lama}")
            print(f"Kondisi: {kondisi_lama}")
            print(f"Catatan: {catatan_lama}")

            print("\n=== Masukkan Data Baru (kosongkan jika tidak ingin di update) ===")

            tanggal_baru = input(f"Tanggal baru (YYYY-MM-DD) [{tanggal_lama}]: ").strip()
            suhu_baru = input(f"Suhu air baru (24-28°C) [{suhu_lama}]: ").strip()
            ph_baru = input(f"pH air baru (6.5-7.5) [{ph_lama}]: ").strip()
            kondisi_baru = input(f"Kondisi ikan baru (Sehat/Sakit) [{kondisi_lama}]: ").strip()
            catatan_baru = input(f"Catatan baru [{catatan_lama}]: ").strip()

            konfirmasi = input("\n Yakin ingin update? (Ya/Tidak): ").strip().lower()

            if konfirmasi == 'ya':
                try:
                    cursor.execute("""
                            UPDATE monitoring 
                            SET tanggal_monitoring = %s, 
                                suhu_air = %s, 
                                ph_air = %s, 
                                kondisi_ikan = %s, 
                                catatan = %s,
                                waktu_dibuat = CURRENT_TIMESTAMP
                            WHERE id_monitoring = %s
                        """, (tanggal_baru, suhu_baru, ph_baru, kondisi_baru, catatan_baru, id_monitoring))
            
                    cursor.connection.commit()
            
                    print("\n Data pemeliharaan berhasil diupdate!")
                except Exception as e:
                    cursor.connection.rollback()
                    print(f"\n Error saat update: {e}")
            else:
                print("\n Update dibatalkan.")
            
            input("\nTekan Enter untuk kembali...")


        elif pilihan == '3':
            # Lihat data pemeliharaan
            cursor.execute("""SELECT m.id_monitoring, m.tanggal_monitoring, m.suhu_air, m.ph_air, m.kondisi_ikan, m.catatan, i.nama_ikan
                FROM monitoring m
                JOIN ikan i ON m.ikan_id_ikan = i.id_ikan
                WHERE m.pengguna_id_pengguna = %s
            """, (id_pengguna,))
            data_list = cursor.fetchall()
            if data_list:
                print("\nData Pemeliharaan:")
                print(tabulate(data_list, headers=['ID Monitoring', 'Tanggal', 'Suhu Air', 'pH Air', 'Kondisi Ikan', 'Catatan', 'Nama Ikan'], tablefmt='grid'))
            else:
                print("Tidak ada data pemeliharaan.")


        elif pilihan == '4':
            cursor.execute("SELECT id_monitoring, tanggal_monitoring, pengguna_id_pengguna FROM monitoring ORDER BY id_monitoring")
            ikan_list = cursor.fetchall()
            
            if not ikan_list:
                print("Tidak ada ikan di database.")
                input("\nTekan Enter untuk kembali...")
                continue
            
            print("\n--- Daftar Ikan ---")
            print(tabulate(ikan_list, headers=['ID', 'Tanggal_monitoring', 'id_pengguna'], tablefmt='grid'))
            # Hapus data
            id_monitoring = input("Masukkan ID Monitoring yang ingin dihapus: ")
            try:
                
                cursor.execute("DELETE FROM monitoring WHERE id_monitoring = %s ", (id_monitoring,))

                cursor.connection.commit()  # Pastikan perubahan tersimpan
                print("hapus data berhasil")
            except Exception as e:
                cursor.connection.rollback()
                print(f" Error saat menghapus: {e}")

        elif pilihan == '5':
            menu_profil(cursor, id_pengguna)


        elif pilihan == '6':
            break
        else:
            print("Pilihan tidak valid!")
        input("enter untuk kembali...")






def fitur_ceo(cursor, id_pengguna, role):
    while True:
        os.system('cls')
        print(f"\n=== Menu CEO (ID: {id_pengguna}) ===")
        print("1. Homepage")
        print("2. Memantau Performa Ikan")
        print("3. Memantau Laporan Penjualan")
        print("4. Lihat Data Pengguna")  
        print("5. Menu profil")
        print("6. Logout ke Menu Utama")
        pilihan = input("Pilih opsi (1-6): ")

        if pilihan == '1':
            homepage_ceo(cursor)
            input("enter jika ingin kembali")
        elif pilihan == '2':
            pantau_performa_ikan(cursor)
        elif pilihan == '3':
            pantau_laporan_penjualan(cursor)
        elif pilihan == '4':
            lihat_data_pengguna(cursor)  
        elif pilihan == '5':
            menu_profil(cursor, id_pengguna)
        elif pilihan == '6':
            print("Logout berhasil. Kembali ke Menu Utama.")
            break
        else:
            print("Pilihan tidak valid!")

def homepage_ceo(cursor):
    os.system('cls')
    # Dashboard ringkas: total ikan, total penjualan hari ini, dll.
    cursor.execute("SELECT COUNT(*) FROM ikan")
    total_ikan = cursor.fetchone()[0]
    
    today = datetime.now().date()
    cursor.execute("SELECT SUM(jumlah_dibayar) FROM transaksi WHERE DATE(tanggal_transaksi) = %s", (today,))
    penjualan_hari_ini = cursor.fetchone()[0] or 0
    
    cursor.execute("SELECT COUNT(*) FROM pesanan WHERE status_pesanan = 'Pending'")
    pesanan_pending = cursor.fetchone()[0]
    
    print("\n=== Homepage CEO ===")
    print(f"Total Ikan: {total_ikan}")
    print(f"Penjualan Hari Ini: {penjualan_hari_ini}")
    print(f"Pesanan Pending: {pesanan_pending}")
    

def pantau_performa_ikan(cursor):
    os.system('cls')
    # Lihat semua data monitoring (CEO bisa lihat semua, tidak terbatas pengguna)
    cursor.execute("""
        SELECT m.id_monitoring, m.tanggal_monitoring, m.suhu_air, m.ph_air, m.kondisi_ikan, m.catatan, i.nama_ikan, p.nama as nama_peternak
        FROM monitoring m
        JOIN ikan i ON m.ikan_id_ikan = i.id_ikan
        JOIN pengguna p ON m.pengguna_id_pengguna = p.id_pengguna
    """)
    data_list = cursor.fetchall()
    if data_list:
        print("\nData Performa Ikan (Semua):")
        print(tabulate(data_list, headers=['ID Monitoring', 'Tanggal', 'Suhu Air', 'pH Air', 'Kondisi Ikan', 'Catatan', 'Nama Ikan', 'Nama Peternak'], tablefmt='grid'))
    else:
        print("Tidak ada data performa ikan.")
    input("enter untuk kembali...")

def pantau_laporan_penjualan(cursor):
    os.system('cls')
    # Input bulan dan tahun, tampilkan laporan penjualan
    bulan = input("Masukkan bulan (MM): ")
    tahun = input("Masukkan tahun (YYYY): ")
    cursor.execute("""
        SELECT t.no_transaksi, p.nama, t.jumlah_dibayar, t.tanggal_transaksi
        FROM transaksi t
        JOIN pengguna p ON t.pengguna_id_pengguna = p.id_pengguna
        WHERE EXTRACT(MONTH FROM t.tanggal_transaksi) = %s AND EXTRACT(YEAR FROM t.tanggal_transaksi) = %s
    """, (bulan, tahun))
    transaksi_list = cursor.fetchall()
    if transaksi_list:
        total_penjualan = sum(t[2] for t in transaksi_list)
        print(f"\nTotal Penjualan Bulan {bulan}/{tahun}: {total_penjualan}")
        print("\nDaftar Transaksi:")
        print(tabulate(transaksi_list, headers=['No Transaksi', 'Nama Pelanggan', 'Jumlah Dibayar', 'Tanggal'], tablefmt='grid'))
    else:
        print("Tidak ada transaksi di bulan tersebut.")
    input("enter untuk kembali...")

def menu_profil(cursor, id_pengguna):
    while True:
        os.system('cls')
        print("\n=== Menu Profil ===")
        print("1. Lihat Profil")
        print("2. Update Profil")
        print("3. Kembali")
        pilihan = input("Pilih opsi (1-3): ")
        
        if pilihan == '1':
            # Lihat profil - PERBAIKI QUERY: tambahkan JOIN untuk ambil role
            cursor.execute("""
                SELECT p.nama, p.username, p.email, p.alamat, ur.nama_role, 
                    p.waktu_dibuat, p.waktu_update 
                FROM pengguna p
                JOIN user_role ur ON p.user_role_id_role = ur.id_role
                WHERE p.id_pengguna = %s
            """, (id_pengguna,))  
            
            profil = cursor.fetchone()
            if profil:
                nama, username, email, alamat, role, waktu_dibuat, waktu_update = profil
                print("\n--- Profil Anda ---")
                print(f"Nama: {nama}")
                print(f"Username: {username}")
                print(f"Email: {email}")
                print(f"Alamat: {alamat}")
                print(f"Role: {role}")
                print(f"Waktu Dibuat: {waktu_dibuat}")
                print(f"Waktu Update Terakhir: {waktu_update}")
            else:
                print("Profil tidak ditemukan.")
            
        elif pilihan == '2':
            # Update profil
            print("\nPilih atribut yang ingin diupdate (kosongkan jika tidak ingin ubah):")
            nama_baru = input("Nama baru: ").strip()
            email_baru = input("Email baru: ").strip()
            alamat_baru = input("Alamat baru: ").strip()
            password_baru = input("Password baru (minimal 8 karakter): ").strip()
            
            # Validasi password baru
            if password_baru:
                if len(password_baru) < 8:
                    print("Password minimal 8 karakter!")
                    continue
                    
                
                cursor.execute("SELECT password FROM pengguna WHERE id_pengguna = %s", (id_pengguna,))
                password_lama_row = cursor.fetchone()
                password_lama = password_lama_row[0] if password_lama_row else None  #  Ambil nilai dari tuple
                
                while password_baru == password_lama:
                    print("Password baru tidak boleh sama dengan password lama! Masukkan password baru lagi.")
                    password_baru = input("Password baru (minimal 8 karakter): ").strip()
                    if not password_baru or len(password_baru) < 8:
                        print("Password minimal 8 karakter!")
                        break
                        
            # Validasi email baru
            if email_baru:
                
                cursor.execute("SELECT email FROM pengguna WHERE id_pengguna = %s", (id_pengguna,))
                email_lama_row = cursor.fetchone()
                email_lama = email_lama_row[0] if email_lama_row else None  #  Ambil nilai dari tuple
                
                while email_baru == email_lama:
                    print("Email baru tidak boleh sama dengan email lama! Masukkan email baru lagi.")
                    email_baru = input("Email baru: ").strip()
                    if not email_baru:
                        print("Email tidak boleh kosong!")
                        break
                        
                # Cek email unik
                cursor.execute("SELECT id_pengguna FROM pengguna WHERE email = %s AND id_pengguna != %s", (email_baru, id_pengguna))
                if cursor.fetchone():
                    print("Email sudah digunakan!")
                    continue
                    
            # Konfirmasi update
            konfirmasi = input("Yakin ingin update profil? (Ya/Tidak): ").strip().lower()
            if konfirmasi != 'ya':
                print("Update dibatalkan.")
                continue
                
            # Update database
            waktu_update = datetime.now()
            cursor.execute("""
                UPDATE pengguna 
                SET nama = COALESCE(%s, nama), 
                    email = COALESCE(%s, email), 
                    alamat = COALESCE(%s, alamat), 
                    password = COALESCE(%s, password), 
                    waktu_update = %s 
                WHERE id_pengguna = %s
            """, (nama_baru or None, email_baru or None, alamat_baru or None, 
                password_baru or None, waktu_update, id_pengguna))
            cursor.connection.commit()
            print("Profil berhasil diupdate!")
            
        elif pilihan == '3':
            break
        else:
            print("Pilihan tidak valid!")
        input("enter untuk kembali...")


def lihat_data_pengguna(cursor):
    while True:
        os.system('cls')
        print("\n=== Data Pengguna Terdaftar ===")
        print("1. Lihat Semua Pengguna")
        print("2. Cari Pengguna Berdasarkan Role")
        print("3. Cari Pengguna Berdasarkan Username")
        print("4. Kembali")
        pilihan = input("Pilih opsi (1-4): ")
        
        if pilihan == '1':
            # Lihat semua pengguna
            cursor.execute("""
                SELECT p.id_pengguna, p.nama, p.username, p.email, p.no_telpon, p.alamat, 
                       ur.nama_role, p.waktu_dibuat, p.waktu_update
                FROM pengguna p
                JOIN user_role ur ON p.user_role_id_role = ur.id_role
                ORDER BY p.id_pengguna
            """)
            pengguna_list = cursor.fetchall()
            
            if pengguna_list:
                print("\n--- Daftar Semua Pengguna ---")
                print(tabulate(pengguna_list, 
                             headers=['ID', 'Nama', 'Username', 'Email', 'No Telpon', 'Alamat', 
                                     'Role', 'Waktu Dibuat', 'Update Terakhir'], 
                             tablefmt='grid'))
                print(f"\nTotal Pengguna: {len(pengguna_list)}")
            else:
                print("Tidak ada pengguna terdaftar.")
                input("enter untuk kembali")
        elif pilihan == '2':
            # Cari berdasarkan role
            print("\nPilih Role:")
            cursor.execute("SELECT id_role, nama_role FROM user_role")
            roles = cursor.fetchall()
            for role in roles:
                print(f"{role[0]}. {role[1]}")
            
            role_id = input("Masukkan ID Role: ").strip()
            cursor.execute("""
                SELECT p.id_pengguna, p.nama, p.username, p.email, p.no_telpon, p.alamat, 
                       ur.nama_role, p.waktu_dibuat, p.waktu_update
                FROM pengguna p
                JOIN user_role ur ON p.user_role_id_role = ur.id_role
                WHERE p.user_role_id_role = %s
                ORDER BY p.id_pengguna
            """, (role_id,))
            pengguna_list = cursor.fetchall()
            
            if pengguna_list:
                print(f"\n--- Pengguna dengan Role {pengguna_list[0][6]} ---")
                print(tabulate(pengguna_list, 
                             headers=['ID', 'Nama', 'Username', 'Email', 'No Telpon', 'Alamat', 
                                     'Role', 'Waktu Dibuat', 'Update Terakhir'], 
                             tablefmt='grid'))
                print(f"\nTotal: {len(pengguna_list)} pengguna")
            else:
                print("Tidak ada pengguna dengan role tersebut.")
            input("enter untuk kembali")
        elif pilihan == '3':
            # Cari berdasarkan username
            username_cari = input("Masukkan username yang dicari: ").strip()
            cursor.execute("""
                SELECT p.id_pengguna, p.nama, p.username, p.email, p.no_telpon, p.alamat, 
                       ur.nama_role, p.waktu_dibuat, p.waktu_update
                FROM pengguna p
                JOIN user_role ur ON p.user_role_id_role = ur.id_role
                WHERE p.username ILIKE %s
            """, (f'%{username_cari}%',))
            pengguna_list = cursor.fetchall()
            
            if pengguna_list:
                print(f"\n--- Hasil Pencarian '{username_cari}' ---")
                print(tabulate(pengguna_list, 
                             headers=['ID', 'Nama', 'Username', 'Email', 'No Telpon', 'Alamat', 
                                     'Role', 'Waktu Dibuat', 'Update Terakhir'], 
                             tablefmt='grid'))
            else:
                print(f"Tidak ada pengguna dengan username '{username_cari}'.")
            input("enter untuk kembali")
        elif pilihan == '4':
            break
        else:
            print("Pilihan tidak valid!")
        input("enter untuk kembali...")

if __name__ == "__main__":
    menu_utama()

