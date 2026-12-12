Smart Expense Tracker - versi APK (Kivy + library C)
APK dibuat otomatis oleh GitHub (gratis), tidak perlu install Android SDK.
1. Buat repository baru di github.com, lalu upload SELURUH isi folder ini (termasuk folder .github).
   Kalau folder .github tidak ikut ke-upload: Add file > Create new file, ketik nama
   .github/workflows/build.yml lalu isi dengan isi file build.yml dari zip ini.
2. Buka tab Actions > Build APK > Run workflow. Tunggu sekitar 15-40 menit (build pertama lama).
3. Setelah hijau, buka run tersebut, download artifact "keuangan-apk" (isinya file .apk).
4. Kirim .apk ke HP, buka, izinkan install dari sumber tidak dikenal.
Tes di laptop (opsional): pip install kivy; gcc -shared -fPIC -DLIB keuangan.c -o libkeuangan.so; python main.py
