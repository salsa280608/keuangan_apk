# main.py - aplikasi Android (Kivy) berwarna, memanggil library C (libkeuangan.so) lewat ctypes
import ctypes, os, re, shutil
from datetime import date, datetime
from kivy.app import App
from kivy.lang import Builder
from kivy.core.window import Window
from kivy.utils import platform, escape_markup
from kivy.metrics import dp
from kivy.uix.label import Label
from kivy.uix.gridlayout import GridLayout
from kivy.graphics import Color, RoundedRectangle

JATAH = 1300000  # jatah bulanan; jatah harian Rp60.000 ada di keuangan.c
HARI_INI = str(date.today())
Window.clearcolor = (.945, .961, .976, 1)
KV = """
<Kartu@BoxLayout>:
    warna: 1, 1, 1, 1
    padding: 10
    canvas.before:
        Color:
            rgba: self.warna
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [14]
<Tombol@Button>:
    background_normal: ""
    background_color: .15, .39, .92, 1
    bold: True
<Pilih@Spinner>:
    background_normal: ""
    background_color: .88, .91, .95, 1
    color: .06, .09, .16, 1
BoxLayout:
    orientation: "vertical"
    padding: 10
    spacing: 8
    Kartu:
        warna: .15, .39, .92, 1
        size_hint_y: None
        height: 52
        Label:
            text: "Smart Expense Tracker"
            bold: True
            font_size: "20sp"
    Kartu:
        size_hint_y: None
        height: 44
        Label:
            id: info
            bold: True
    GridLayout:
        cols: 2
        spacing: 4
        size_hint_y: None
        height: 150
        TextInput:
            id: tgl
            multiline: False
        Pilih:
            id: tipe
            text: "Keluar"
            values: ["Keluar", "Masuk"]
        Pilih:
            id: kat
            text: "makan"
            values: ["makan", "transportasi", "hiburan", "akademik", "lainnya"]
        TextInput:
            id: jml
            multiline: False
            input_filter: "int"
            hint_text: "Jumlah (Rp)"
        TextInput:
            id: ket
            multiline: False
            hint_text: "Keterangan / kata kunci cari"
        TextInput:
            id: idd
            multiline: False
            input_filter: "int"
            hint_text: "ID (untuk edit/hapus)"
    GridLayout:
        cols: 4
        spacing: 4
        size_hint_y: None
        height: 90
        Tombol:
            text: "Tambah"
            on_release: app.tambah()
        Tombol:
            text: "Edit"
            background_color: .96, .62, .04, 1
            on_release: app.edit()
        Tombol:
            text: "Hapus"
            background_color: .86, .15, .15, 1
            on_release: app.hapus()
        Tombol:
            text: "Ringkasan"
            background_color: .09, .64, .29, 1
            on_release: app.ringkasan()
        Tombol:
            text: "Semua"
            background_color: .39, .45, .55, 1
            on_release: app.muat()
        Tombol:
            text: "Cari"
            background_color: .39, .45, .55, 1
            on_release: app.muat(app.c("cari", app.ket()))
        Tombol:
            text: "Terbesar"
            background_color: .39, .45, .55, 1
            on_release: app.muat(app.c("sort", "desc"))
        Tombol:
            text: "Terkecil"
            background_color: .39, .45, .55, 1
            on_release: app.muat(app.c("sort", "asc"))
    Kartu:
        ScrollView:
            do_scroll_x: True
            do_scroll_y: True
            GridLayout:
                id: out
                cols: 1
                size_hint: 1, None
                height: self.minimum_height
                spacing: dp(6)
                padding: dp(4)
"""

def rp(x): return "Rp " + f"{int(x):,}".replace(",", ".")

def tabel(teks):
    pola = r"\\[(\\d+)\\] (\\S+) \\| (\\w+)\\s*\\| (\\S+)\\s*\\| Rp(\\d+) \\| (.*)"
    return re.findall(pola, teks)


class KeuanganApp(App):
    def build(self):
        os.chdir(self.user_data_dir)  # folder yang bisa ditulis di HP
        aw = os.path.dirname(os.path.abspath(__file__))
        if not os.path.exists("data.txt") and os.path.exists(aw + "/data.txt"): shutil.copy(aw + "/data.txt", "data.txt")  # data contoh
        self.lib = ctypes.CDLL("libkeuangan.so" if platform == "android" else aw + "/libkeuangan.so")
        self.lib.jalan.restype = ctypes.c_char_p
        self.w = Builder.load_string(KV)
        self.w.ids.tgl.text = HARI_INI
        self.muat()
        return self.w

    def c(self, *a): return self.lib.jalan("\t".join(map(str, a)).encode()).decode().strip()
    def ket(self): return self.w.ids.ket.text.strip().lower().replace(" ", "_") or "-"

    def tampil_pesan(self, pesan):
        out = self.w.ids.out
        out.clear_widgets()
        out.add_widget(Label(
            text=f"[b]{escape_markup(pesan)}[/b]", markup=True,
            color=(.78,.14,.14,1) if "DITOLAK" in pesan or "tidak" in pesan.lower() else (.08,.48,.22,1),
            size_hint_y=None, height=dp(48), halign="left", valign="middle"
        ))

    def tampil_tabel(self, teks):
        out = self.w.ids.out
        out.clear_widgets()
        data = tabel(teks)
        if not data:
            self.tampil_pesan(teks.strip() or "Belum ada data transaksi.")
            return

        kolom = ["ID", "Tanggal", "Jenis", "Kategori", "Jumlah", "Keterangan"]
        lebar = [dp(48), dp(112), dp(88), dp(112), dp(132), dp(250)]
        tabel_widget = GridLayout(
            cols=6, size_hint=(None,None), width=sum(lebar),
            height=dp(42*(len(data)+1)), spacing=dp(2),
            row_default_height=dp(42), row_force_default=True
        )

        for j, nama in enumerate(kolom):
            cell = Label(text=f"[b]{nama}[/b]", markup=True, color=(1,1,1,1),
                         size_hint=(None,None), size=(lebar[j],dp(42)),
                         halign="center", valign="middle", font_size="12sp")
            with cell.canvas.before:
                Color(.15,.39,.92,1)
                RoundedRectangle(pos=cell.pos, size=cell.size, radius=[dp(4)])
            tabel_widget.add_widget(cell)

        for ident,tanggal,jenis,kategori,jumlah,ket in data:
            nilai = [ident, tanggal, jenis.title(), kategori.replace("_"," "),
                     rp(jumlah), ket.replace("_"," ")]
            for j, val in enumerate(nilai):
                warna = (.08,.52,.25,1) if jenis=="MASUK" and j==2 else ((.78,.16,.16,1) if jenis=="KELUAR" and j==2 else (.08,.11,.17,1))
                cell = Label(text=val, color=warna, size_hint=(None,None),
                             size=(lebar[j],dp(42)), halign="center", valign="middle",
                             text_size=(lebar[j]-dp(6),None), font_size="11sp")
                with cell.canvas.before:
                    Color(.94,.96,.98,1)
                    RoundedRectangle(pos=cell.pos, size=cell.size, radius=[dp(4)])
                tabel_widget.add_widget(cell)
        out.add_widget(tabel_widget)

    def muat(self, teks=None, pesan=""):
        i = self.w.ids
        if pesan:
            self.tampil_pesan(pesan)
        else:
            self.tampil_tabel(teks or self.c("list", "-", "-"))
        sisa = int(self.c("sisa", HARI_INI))
        i.info.text = "Sisa jatah hari ini: " + rp(sisa)
        i.info.color = (.86, .15, .15, 1) if sisa == 0 else (.09, .64, .29, 1)

    def lapor(self, pesan):
        self.muat(pesan=pesan.strip())

    def form(self):  # validasi input
        i = self.w.ids
        try: tgl = str(datetime.strptime(i.tgl.text, "%Y-%m-%d").date())
        except ValueError: self.tampil_pesan("Format tanggal salah! Pakai YYYY-MM-DD"); return
        if not i.jml.text.isdigit() or int(i.jml.text) <= 0: self.tampil_pesan("Jumlah harus angka positif!"); return
        tipe = "M" if i.tipe.text == "Masuk" else "K"
        return tgl, tipe, i.kat.text if tipe == "K" else "uang_saku", int(i.jml.text), self.ket()

    def tambah(self):
        f = self.form()
        if f: self.lapor(self.c("add", *f))

    def edit(self):
        f = self.form()
        if f: self.lapor(self.c("edit", self.w.ids.idd.text or 0, f[2], f[3], f[4]))

    def hapus(self): self.lapor(self.c("del", self.w.ids.idd.text or 0))

    def ringkasan(self):
        bln = self.w.ids.tgl.text[:7]  # bulan dari kolom tanggal
        baris = self.c("ringkas", bln).split("\n")
        masuk, keluar = map(int, baris[0].split())
        per = {}
        for b in baris[1:]:
            k, v = b.split(); per[k] = per.get(k, 0) + int(v)
        persen = keluar * 100 // JATAH
        if persen >= 100: s, w = "MERAH - Melebihi anggaran!", "dc2626"
        elif persen >= 90: s, w = "ORANYE - Hampir habis", "ea580c"
        elif persen >= 70: s, w = "KUNING - Waspada", "ca8a04"
        else: s, w = "HIJAU - Aman", "16a34a"
        t = f"[b]RINGKASAN {bln}[/b]\nMasuk  : [color=16a34a]{rp(masuk)}[/color]\nKeluar : [color=dc2626]{rp(keluar)}[/color]\nSaldo  : [b]{rp(masuk - keluar)}[/b]\nJatah  : {rp(JATAH)}\nTerpakai {persen}%: [color={w}][b]{s}[/b][/color]\n\n"
        urut = sorted(per.items(), key=lambda x: -x[1])
        for k, v in urut: t += f"{k}  [color=64748b]{rp(v)}[/color]\n[color=3b82f6]{'|' * (v * 40 // urut[0][1])}[/color]\n"
        if urut and urut[0][1] * 100 // keluar >= 40:
            t += f"\n[color=ca8a04][b]Saran:[/b] {urut[0][0]} {urut[0][1] * 100 // keluar}% dari total, coba dihemat (misal bawa bekal).[/color]"
        out = self.w.ids.out
        out.clear_widgets()
        out.add_widget(Label(
            text=t, markup=True, color=(.06,.09,.16,1),
            font_size="13sp", size_hint_y=None,
            height=dp(max(230, 28*(len(urut)+7))),
            halign="left", valign="top",
            text_size=(self.w.width-dp(50), None)
        ))

KeuanganApp().run()
