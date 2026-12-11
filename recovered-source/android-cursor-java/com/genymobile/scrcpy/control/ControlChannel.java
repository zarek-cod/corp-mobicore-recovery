package com.genymobile.scrcpy.control;

import android.os.Process;

public abstract class ControlChannel {
public DeviceMessageWriter c;
public boolean l;
public static boolean e(long j) {
        return j == 1 || j == 3;
    }

public static boolean g(long j) {
        return j == 1 || j == 3 || j == 2 || j == 5;
    }

public static double i(double d, int i, int i2, boolean z) {
        if (i2 <= 1) {
            return 0.0d;
        }
        if (i <= 1) {
            return z ? Math.max(0.0d, Math.min(((double) i2) - 1.0d, d)) : d;
        }
        double d2 = i2;
        double d3 = (d * d2) / ((double) i);
        if (z) {
            if (d3 < 0.0d) {
                return 0.0d;
            }
            double d4 = d2 - 1.0d;
            if (d3 > d4) {
                return d4;
            }
        }
        return d3;
    }

public static boolean f(a aVar, long j) {
        ControlMessage controlMessage;
        if (aVar.b || (controlMessage = aVar.a) == null || controlMessage.getType() != 2) {
            return false;
        }
        int action = aVar.a.getAction();
        if (action != 1 && action != 3) {
            return false;
        }
        long j2 = aVar.c;
        if (j2 < 1000) {
            return false;
        }
        long jD = h.d(j2);
        return jD > 0 && j - jD < 17000000;
    }

public void send(DeviceMessage deviceMessage) throws java.io.IOException {
        if (!this.l) {
            this.l = true;
            try {
                Process.setThreadPriority(-4);
            } catch (Throwable unused) {
            }
        }
        this.c.write(deviceMessage);
    }
}
