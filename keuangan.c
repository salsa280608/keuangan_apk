// keuangan.c - logika: CRUD, jatah harian, linear search, sorting, ringkasan
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef LIB  // mode library untuk Android: output printf ditampung ke buffer
#include <stdarg.h>
static char buf[100000], *out = buf;
static void P(const char *fmt, ...) {
    va_list a; va_start(a, fmt);
    size_t sisa = buf + sizeof buf - out;
    int w = vsnprintf(out, sisa, fmt, a); va_end(a);
    if (w > 0) out += (size_t)w < sisa ? (size_t)w : sisa - 1;
}
#define printf P
#define main jalan_main
#endif
#define LIMIT 60000  // jatah pengeluaran per hari

typedef struct { int id; char tgl[11]; char tipe; char kat[16]; int jml; char ket[30]; } Rec;
Rec d[1000]; int n = 0;

void load() {
    FILE *f = fopen("data.txt", "r");
    if (!f) return;
    while (fscanf(f, "%d %10s %c %15s %d %29s", &d[n].id, d[n].tgl, &d[n].tipe, d[n].kat, &d[n].jml, d[n].ket) == 6) n++;
    fclose(f);
}
void save() {
    FILE *f = fopen("data.txt", "w");
    for (int i = 0; i < n; i++) fprintf(f, "%d %s %c %s %d %s\n", d[i].id, d[i].tgl, d[i].tipe, d[i].kat, d[i].jml, d[i].ket);
    fclose(f);
}
int harian(const char *tgl) {  // total pengeluaran pada satu tanggal
    int t = 0;
    for (int i = 0; i < n; i++) if (d[i].tipe == 'K' && !strcmp(d[i].tgl, tgl)) t += d[i].jml;
    return t;
}
int cari_id(int id) {  // linear search berdasarkan ID
    for (int i = 0; i < n; i++) if (d[i].id == id) return i;
    return -1;
}
void show(Rec *r) { printf("[%d] %s | %-6s | %-12s | Rp%d | %s\n", r->id, r->tgl, r->tipe == 'M' ? "MASUK" : "KELUAR", r->kat, r->jml, r->ket); }
int cocok(Rec *r, char *bln, char *kat) {  // filter bulan (YYYY-MM) & kategori, "-" = semua
    return (!strcmp(bln, "-") || !strncmp(r->tgl, bln, 7)) && (!strcmp(kat, "-") || !strcmp(r->kat, kat));
}

int main(int argc, char *argv[]) {
    if (argc < 2) return 1;
    load();
    char *c = argv[1];

    if (!strcmp(c, "add") && argc == 7) {                // CREATE: tgl tipe kat jml ket
        int jml = atoi(argv[5]), t = harian(argv[2]);
        if (jml <= 0) { printf("Jumlah harus lebih dari 0.\n"); return 1; }
        if (argv[3][0] == 'K' && t + jml > LIMIT) {
            printf("DITOLAK! Melebihi jatah harian Rp%d. Sisa hari ini: Rp%d\n", LIMIT, LIMIT - t);
            return 1;
        }
        Rec *r = &d[n];
        r->id = n ? d[n - 1].id + 1 : 1; r->tipe = argv[3][0]; r->jml = jml;
        snprintf(r->tgl, sizeof r->tgl, "%s", argv[2]);
        snprintf(r->kat, sizeof r->kat, "%s", argv[4]);
        snprintf(r->ket, sizeof r->ket, "%s", argv[6]);
        n++; save(); printf("Tersimpan.\n");
    }
    else if (!strcmp(c, "list") && argc == 4) {          // READ: bulan kategori
        int ada = 0;
        for (int i = 0; i < n; i++) if (cocok(&d[i], argv[2], argv[3])) { show(&d[i]); ada = 1; }
        if (!ada) printf("Belum ada data.\n");
    }
    else if (!strcmp(c, "edit") && argc == 6) {          // UPDATE: id kat jml ket
        int i = cari_id(atoi(argv[2])), jml = atoi(argv[4]);
        if (i < 0 || jml <= 0) { printf("ID tidak ditemukan / jumlah tidak valid.\n"); return 1; }
        if (d[i].tipe == 'K' && harian(d[i].tgl) - d[i].jml + jml > LIMIT) { printf("DITOLAK! Melebihi jatah harian.\n"); return 1; }
        snprintf(d[i].kat, sizeof d[i].kat, "%s", argv[3]); d[i].jml = jml;
        snprintf(d[i].ket, sizeof d[i].ket, "%s", argv[5]);
        save(); printf("Data diubah.\n");
    }
    else if (!strcmp(c, "del") && argc == 3) {           // DELETE
        int i = cari_id(atoi(argv[2]));
        if (i < 0) { printf("ID tidak ditemukan.\n"); return 1; }
        for (; i < n - 1; i++) d[i] = d[i + 1];
        n--; save(); printf("Data dihapus.\n");
    }
    else if (!strcmp(c, "cari") && argc == 3) {          // LINEAR SEARCH kategori / keterangan
        int ada = 0;
        for (int i = 0; i < n; i++) if (strstr(d[i].kat, argv[2]) || strstr(d[i].ket, argv[2])) { show(&d[i]); ada = 1; }
        if (!ada) printf("Tidak ditemukan.\n");
    }
    else if (!strcmp(c, "sort") && argc == 3) {          // SORTING bubble sort by jumlah
        int desc = !strcmp(argv[2], "desc");
        for (int i = 0; i < n - 1; i++)
            for (int j = 0; j < n - i - 1; j++)
                if (desc ? d[j].jml < d[j + 1].jml : d[j].jml > d[j + 1].jml) { Rec t = d[j]; d[j] = d[j + 1]; d[j + 1] = t; }
        for (int i = 0; i < n; i++) if (d[i].tipe == 'K') show(&d[i]);  // hanya tampilan, tidak disimpan
    }
    else if (!strcmp(c, "ringkas") && argc == 3) {       // baris 1: masuk keluar; sisanya: kategori jumlah
        int masuk = 0, keluar = 0;
        for (int i = 0; i < n; i++) if (cocok(&d[i], argv[2], "-")) { if (d[i].tipe == 'M') masuk += d[i].jml; else keluar += d[i].jml; }
        printf("%d %d\n", masuk, keluar);
        for (int i = 0; i < n; i++) if (d[i].tipe == 'K' && cocok(&d[i], argv[2], "-")) printf("%s %d\n", d[i].kat, d[i].jml);
    }
    else if (!strcmp(c, "sisa") && argc == 3) printf("%d\n", LIMIT - harian(argv[2]));
    return 0;
}

#ifdef LIB
const char *jalan(const char *cmd) {  // dipanggil dari Python (ctypes); argumen dipisah TAB
    char *argv[12] = {"keuangan"}, tmp[400]; int argc = 1;
    snprintf(tmp, sizeof tmp, "%s", cmd); out = buf; buf[0] = 0; n = 0;
    for (char *t = strtok(tmp, "\t"); t && argc < 12; t = strtok(NULL, "\t")) argv[argc++] = t;
    jalan_main(argc, argv);
    return buf;
}
#endif
