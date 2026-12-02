package id.genta.gentawaktu;

import android.content.Intent;
import android.os.Build;
import android.os.Bundle;
import android.view.WindowManager;

import org.kivy.android.PythonActivity;

/**
 * Activity utama Genta Waktu (turunan PythonActivity milik Kivy).
 *
 * Kenapa perlu Java? Saat HP terkunci, Kivy sedang "dijeda" sehingga kode Python belum berjalan.
 * Jadi izin tampil di atas layar kunci HARUS dipasang oleh Java, tepat saat alarm membuka aplikasi
 * (aksi .DERING dari notifikasi layar penuh, atau .ALARM dari jam alarm sistem).
 * Setelah alarm selesai, Python mencabutnya lagi (platform/android.py: mode_dering(False)).
 */
public class GentaActivity extends PythonActivity {

    private void tampilDiAtasLayarKunci(Intent intent) {
        String aksi = intent != null ? intent.getAction() : null;
        boolean alarm = aksi != null && (aksi.endsWith(".DERING") || aksi.endsWith(".ALARM"));
        if (!alarm) {
            return;
        }
        if (Build.VERSION.SDK_INT >= 27) {
            setShowWhenLocked(true);
            setTurnScreenOn(true);
        }
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_SHOW_WHEN_LOCKED
                | WindowManager.LayoutParams.FLAG_TURN_SCREEN_ON
                | WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        tampilDiAtasLayarKunci(getIntent());
        super.onCreate(savedInstanceState);
    }

    @Override
    protected void onNewIntent(Intent intent) {
        tampilDiAtasLayarKunci(intent);
        super.onNewIntent(intent);
    }
}
