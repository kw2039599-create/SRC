package com.worldonline.client;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.DialogInterface;
import android.graphics.Color;
import android.opengl.GLSurfaceView;
import android.os.Bundle;
import android.text.InputType;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.View;
import android.view.Window;
import android.view.WindowManager;
import android.view.inputmethod.BaseInputConnection;
import android.view.inputmethod.EditorInfo;
import android.view.inputmethod.InputConnection;
import android.view.inputmethod.InputMethodManager;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import java.io.BufferedReader;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.InputStreamReader;
import java.util.Map;

import javax.microedition.khronos.egl.EGLConfig;
import javax.microedition.khronos.opengles.GL10;

public class MainActivity extends Activity {
    private GLSurfaceView mGLView;
    private static MainActivity sInstance;
    private static android.widget.EditText sLiveEditText;
    private static volatile boolean sResetPending = false;
    private static final String LIVE_PAD = "                                                                ";

    // The game is made for 60 frames per second (PC client and iOS build both run at 60).
    // Without a limit, phones with 90/120/144 Hz screens render every screen refresh:
    // up to 2.4x the CPU/GPU work, which only produces heat and battery drain.
    private static final float TARGET_FPS = 60.0f;

    // Ask Android to drive this window at 60 Hz (same resolution).
    private void requestSixtyHzDisplayMode() {
        try {
            Window window = getWindow();
            WindowManager.LayoutParams lp = window.getAttributes();
            lp.preferredRefreshRate = TARGET_FPS;
            if (android.os.Build.VERSION.SDK_INT >= 23) {
                android.view.Display display = getWindowManager().getDefaultDisplay();
                android.view.Display.Mode current = display.getMode();
                android.view.Display.Mode best = null;
                for (android.view.Display.Mode mode : display.getSupportedModes()) {
                    if (mode.getPhysicalWidth() != current.getPhysicalWidth()
                            || mode.getPhysicalHeight() != current.getPhysicalHeight()) {
                        continue;
                    }
                    float diff = Math.abs(mode.getRefreshRate() - TARGET_FPS);
                    if (diff > 1.5f) {
                        continue;
                    }
                    if (best == null || diff < Math.abs(best.getRefreshRate() - TARGET_FPS)) {
                        best = mode;
                    }
                }
                if (best != null) {
                    lp.preferredDisplayModeId = best.getModeId();
                }
            }
            window.setAttributes(lp);
        } catch (Throwable ignored) {
        }
    }

    // Android 11+: also tell the compositor that this surface produces 60 fps content.
    private static void requestSixtyFpsSurface(android.view.SurfaceHolder holder) {
        if (android.os.Build.VERSION.SDK_INT < 30 || holder == null) {
            return;
        }
        try {
            android.view.Surface surface = holder.getSurface();
            if (surface != null && surface.isValid()) {
                surface.setFrameRate(TARGET_FPS, android.view.Surface.FRAME_RATE_COMPATIBILITY_DEFAULT);
            }
        } catch (Throwable ignored) {
        }
    }

    // Refresh rate the screen is really running at right now (0 if unknown).
    private float getCurrentDisplayRefreshRate() {
        try {
            return getWindowManager().getDefaultDisplay().getRefreshRate();
        } catch (Throwable ignored) {
            return 0.0f;
        }
    }

    public static android.widget.EditText getOrCreateLiveEditText() {
        return sLiveEditText;
    }

    public static boolean isResettingLiveEditText() {
        return sResetPending;
    }

    public static void resetLiveEditTextOnUiThread() {
        final MainActivity act = sInstance;
        if (act == null) return;
        sResetPending = true;
        act.runOnUiThread(new Runnable() {
            @Override
            public void run() {
                try {
                    if (sLiveEditText != null) {
                        sLiveEditText.setText(LIVE_PAD);
                        sLiveEditText.setSelection(LIVE_PAD.length());
                    }
                } finally {
                    sResetPending = false;
                }
            }
        });
    }

    public static void setSoftKeyboardVisibleOnUiThread(final boolean show) {
        final MainActivity act = sInstance;
        if (act == null) return;
        act.runOnUiThread(new Runnable() {
            @Override
            public void run() {
                if (sLiveEditText == null) return;
                InputMethodManager imm = (InputMethodManager) act.getSystemService(Context.INPUT_METHOD_SERVICE);
                if (imm == null) return;
                if (show) {
                    sLiveEditText.requestFocus();
                    sLiveEditText.setSelection(sLiveEditText.getText().length());
                    imm.showSoftInput(sLiveEditText, 0);
                } else {
                    imm.hideSoftInputFromWindow(sLiveEditText.getWindowToken(), 0);
                }
            }
        });
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        sInstance = this;

        requestWindowFeature(Window.FEATURE_NO_TITLE);
        getWindow().setFlags(
                WindowManager.LayoutParams.FLAG_FULLSCREEN | WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON,
                WindowManager.LayoutParams.FLAG_FULLSCREEN | WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON
        );
        hideSystemBars();

        mGLView = new GLSurfaceView(this);
        mGLView.setEGLContextClientVersion(3);
        mGLView.setEGLConfigChooser(8, 8, 8, 8, 24, 0);
        mGLView.setPreserveEGLContextOnPause(true);
        mGLView.setRenderer(new Renderer());
        mGLView.getHolder().addCallback(new android.view.SurfaceHolder.Callback() {
            @Override
            public void surfaceCreated(android.view.SurfaceHolder holder) {
                requestSixtyFpsSurface(holder);
            }

            @Override
            public void surfaceChanged(android.view.SurfaceHolder holder, int format, int width, int height) {
                requestSixtyFpsSurface(holder);
            }

            @Override
            public void surfaceDestroyed(android.view.SurfaceHolder holder) {
            }
        });
        requestSixtyHzDisplayMode();
        mGLView.setFocusable(false);
        mGLView.setFocusableInTouchMode(false);

        FrameLayout rootLayout = new FrameLayout(this);
        rootLayout.addView(mGLView, new FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT,
                FrameLayout.LayoutParams.MATCH_PARENT));

        sLiveEditText = new android.widget.EditText(this);
        sLiveEditText.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS | InputType.TYPE_TEXT_FLAG_MULTI_LINE);
        sLiveEditText.setImeOptions(EditorInfo.IME_FLAG_NO_EXTRACT_UI | EditorInfo.IME_FLAG_NO_FULLSCREEN | EditorInfo.IME_ACTION_DONE);
        sLiveEditText.setBackgroundColor(Color.TRANSPARENT);
        sLiveEditText.setTextColor(Color.TRANSPARENT);
        sLiveEditText.setCursorVisible(false);
        sLiveEditText.setFocusable(true);
        sLiveEditText.setFocusableInTouchMode(true);
        sLiveEditText.setText(LIVE_PAD);
        sLiveEditText.setSelection(LIVE_PAD.length());
        rootLayout.addView(sLiveEditText, new FrameLayout.LayoutParams(1, 1));
        sLiveEditText.requestFocus();

        Button kbButton = new Button(this);
        kbButton.setText("⌨");
        kbButton.setTextColor(Color.WHITE);
        kbButton.setBackgroundColor(Color.argb(120, 0, 0, 0));
        kbButton.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                mGLView.requestFocus();
                InputMethodManager imm = (InputMethodManager) getSystemService(Context.INPUT_METHOD_SERVICE);
                if (imm != null) {
                    imm.toggleSoftInput(InputMethodManager.SHOW_FORCED, 0);
                }
            }
        });

        FrameLayout.LayoutParams btnParams = new FrameLayout.LayoutParams(110, 90);
        btnParams.gravity = Gravity.TOP | Gravity.END;
        btnParams.topMargin = 16;
        btnParams.rightMargin = 16;
        //rootLayout.addView(kbButton, btnParams);

        Button logButton = new Button(this);
        logButton.setText("LOG");
        logButton.setTextSize(11);
        logButton.setTextColor(Color.YELLOW);
        logButton.setBackgroundColor(Color.argb(160, 0, 0, 0));
        logButton.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                showLogDialog();
            }
        });

        FrameLayout.LayoutParams logParams = new FrameLayout.LayoutParams(130, 90);
        logParams.gravity = Gravity.TOP | Gravity.END;
        logParams.topMargin = 16;
        logParams.rightMargin = 140;
        //rootLayout.addView(logButton, logParams);

        setContentView(rootLayout);
    }

    private void showLogDialog() {
        File baseDir = getExternalFilesDir(null);
        StringBuilder sb = new StringBuilder();

        sb.append("=== GLTHREAD STATE ===\n");
        for (Map.Entry<Thread, StackTraceElement[]> entry : Thread.getAllStackTraces().entrySet()) {
            Thread t = entry.getKey();
            if (t.getName().contains("GLThread")) {
                sb.append(t.getName()).append(" | State: ").append(t.getState()).append("\n");
                for (StackTraceElement ste : entry.getValue()) {
                    sb.append("  at ").append(ste.toString()).append("\n");
                }
            }
        }
        sb.append("\n");

        sb.append("=== NATIVE C++ LOGCAT (LAST 120 LINES) ===\n");
        sb.append(readLogcat(120)).append("\n\n");

        sb.append("=== ERRLOG.TXT ===\n");
        sb.append(readTail(new File(baseDir, "errlog.txt"), 4000)).append("\n\n");

        sb.append("=== LOG.TXT (LAST 4KB) ===\n");
        sb.append(readTail(new File(baseDir, "log.txt"), 4000)).append("\n");

        final String fullLog = sb.toString();

        ScrollView scroll = new ScrollView(this);
        TextView tv = new TextView(this);
        tv.setText(fullLog);
        tv.setTextColor(Color.WHITE);
        tv.setBackgroundColor(Color.parseColor("#111111"));
        tv.setTextSize(11);
        tv.setPadding(24, 24, 24, 24);
        tv.setTextIsSelectable(true);
        scroll.addView(tv);

        new AlertDialog.Builder(this)
                .setTitle("Diagnostic Logs")
                .setView(scroll)
                .setPositiveButton("COPY LOG", new DialogInterface.OnClickListener() {
                    @Override
                    public void onClick(DialogInterface dialog, int which) {
                        ClipboardManager cb = (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
                        if (cb != null) {
                            cb.setPrimaryClip(ClipData.newPlainText("WorldOnlineLog", fullLog));
                            Toast.makeText(MainActivity.this, "Copied to clipboard!", Toast.LENGTH_SHORT).show();
                        }
                    }
                })
                .setNegativeButton("CLOSE", null)
                .show();
    }

    private String readLogcat(int maxLines) {
        try {
            Process proc = Runtime.getRuntime().exec(new String[]{"logcat", "-d", "-v", "time", "-t", String.valueOf(maxLines)});
            BufferedReader reader = new BufferedReader(new InputStreamReader(proc.getInputStream()));
            StringBuilder sb = new StringBuilder();
            String line;
            while ((line = reader.readLine()) != null) {
                sb.append(line).append("\n");
            }
            reader.close();
            return sb.length() > 0 ? sb.toString() : "[Logcat returned empty]";
        } catch (Exception e) {
            return "[Error reading logcat: " + e.getMessage() + "]";
        }
    }

    private String readTail(File file, int maxBytes) {
        if (!file.exists()) {
            return "[File does not exist]";
        }
        if (file.length() == 0) {
            return "[File is empty (0 bytes)]";
        }
        FileInputStream fis = null;
        try {
            fis = new FileInputStream(file);
            long len = file.length();
            if (len > maxBytes) {
                fis.skip(len - maxBytes);
            }
            ByteArrayOutputStream bos = new ByteArrayOutputStream();
            byte[] buf = new byte[4096];
            int n;
            while ((n = fis.read(buf)) != -1) {
                bos.write(buf, 0, n);
            }
            return bos.toString("UTF-8");
        } catch (Exception e) {
            return "[Error reading file: " + e.getMessage() + "]";
        } finally {
            if (fis != null) try { fis.close(); } catch (Exception ignored) {}
        }
    }

    private void queueKeyEvent(final int keyCode, final int unicodeChar) {
        if (mGLView != null) {
            mGLView.queueEvent(new Runnable() {
                @Override
                public void run() {
                    NativeLib.keyEvent(keyCode, unicodeChar);
                }
            });
        }
    }

    @Override
    public boolean dispatchKeyEvent(KeyEvent event) {
        if (event.getAction() == KeyEvent.ACTION_DOWN) {
            int keyCode = event.getKeyCode();
            if (keyCode == KeyEvent.KEYCODE_DEL) {
                queueKeyEvent(KeyEvent.KEYCODE_DEL, 0);
                return true;
            } else if (keyCode == KeyEvent.KEYCODE_ENTER || keyCode == KeyEvent.KEYCODE_NUMPAD_ENTER) {
                queueKeyEvent(KeyEvent.KEYCODE_ENTER, 0);
                return true;
            } else if (keyCode == KeyEvent.KEYCODE_TAB) {
                queueKeyEvent(KeyEvent.KEYCODE_TAB, 0);
                return true;
            } else {
                int unicode = event.getUnicodeChar(event.getMetaState());
                if (unicode >= 32) {
                    queueKeyEvent(keyCode, unicode);
                    return true;
                }
            }
        } else if (event.getAction() == KeyEvent.ACTION_MULTIPLE && event.getCharacters() != null) {
            String chars = event.getCharacters();
            for (int i = 0; i < chars.length(); i++) {
                queueKeyEvent(0, chars.charAt(i));
            }
            return true;
        }
        return super.dispatchKeyEvent(event);
    }

    @Override
    protected void onPause() {
        super.onPause();
        if (mGLView != null) {
            mGLView.onPause();
        }
    }

    private void hideSystemBars() {
        getWindow().getDecorView().setSystemUiVisibility(
                View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                        | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
                        | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                        | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                        | View.SYSTEM_UI_FLAG_FULLSCREEN
                        | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) {
            hideSystemBars();
        }
    }

    @Override
    protected void onResume() {
        super.onResume();
        hideSystemBars();
        if (mGLView != null) {
            mGLView.onResume();
        }
    }

    @Override
    public boolean onTouchEvent(MotionEvent event) {
        if (mGLView == null) {
            return true;
        }
        final int actionMasked = event.getActionMasked();
        if (actionMasked == MotionEvent.ACTION_MOVE) {
            final int count = event.getPointerCount();
            for (int i = 0; i < count; i++) {
                final int pid = event.getPointerId(i) & 0x3;
                final float px = event.getX(i);
                final float py = event.getY(i);
                final int packedAction = (pid << 8) | MotionEvent.ACTION_MOVE;
                mGLView.queueEvent(new Runnable() {
                    @Override
                    public void run() {
                        NativeLib.touchEvent(packedAction, px, py);
                    }
                });
            }
        } else {
            final int idx = event.getActionIndex();
            final int pid = event.getPointerId(idx) & 0x3;
            final float px = event.getX(idx);
            final float py = event.getY(idx);
            final int packedAction = (pid << 8) | actionMasked;
            mGLView.queueEvent(new Runnable() {
                @Override
                public void run() {
                    NativeLib.touchEvent(packedAction, px, py);
                }
            });
        }
        return true;
    }

    @Override
    protected void onDestroy() {
        super.onDestroy();
        if (isFinishing()) {
            System.exit(0);
        }
    }

    private class Renderer implements GLSurfaceView.Renderer {
        private volatile boolean mInitialized = false;

        @Override
        public void onSurfaceCreated(GL10 gl, EGLConfig config) {
        }

        @Override
        public void onSurfaceChanged(GL10 gl, int width, int height) {
            if (width <= 0 || height <= 0) {
                return;
            }
            NativeLib.init(MainActivity.this.getAssets(), width, height);
            mInitialized = true;
        }

        // Fallback frame limiter. Only used when the phone refused the 60 Hz request above and
        // keeps the screen at 100 Hz or more: the game then draws every second refresh
        // (60 fps on 120 Hz, 72 fps on 144 Hz). At 60 Hz and 90 Hz it never sleeps.
        private long mFrameIntervalNs = 0L;
        private long mNextFrameNs = 0L;
        private int mRefreshCheckCountdown = 0;

        private void limitFrameRate() {
            if (--mRefreshCheckCountdown <= 0) {
                mRefreshCheckCountdown = 120;
                float hz = getCurrentDisplayRefreshRate();
                long interval = (hz >= 100.0f && hz <= 400.0f) ? (long) (2.0e9 / hz) : 0L;
                if (interval != mFrameIntervalNs) {
                    mFrameIntervalNs = interval;
                    mNextFrameNs = 0L;
                }
            }
            if (mFrameIntervalNs <= 0L) {
                return;
            }
            long now = System.nanoTime();
            if (mNextFrameNs == 0L || now - mNextFrameNs > mFrameIntervalNs) {
                // First frame, or the game is slower than the limit: nothing to wait for.
                mNextFrameNs = now + mFrameIntervalNs;
                return;
            }
            long waitNs = mNextFrameNs - now;
            if (waitNs > 0L) {
                try {
                    Thread.sleep(waitNs / 1000000L, (int) (waitNs % 1000000L));
                } catch (InterruptedException ignored) {
                }
            }
            mNextFrameNs += mFrameIntervalNs;
        }

        @Override
        public void onDrawFrame(GL10 gl) {
            if (mInitialized) {
                limitFrameRate();
                NativeLib.render();
            }
        }
    }
}