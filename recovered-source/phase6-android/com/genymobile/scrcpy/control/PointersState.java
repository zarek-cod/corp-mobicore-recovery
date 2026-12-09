package com.genymobile.scrcpy.control;

import android.view.MotionEvent;
import com.genymobile.scrcpy.model.Point;
import java.util.ArrayList;

/* JADX INFO: loaded from: classes.dex */
public class PointersState {
    public static final int MAX_POINTERS = 10;
    public static final boolean d = !"0".equals(System.getenv("MOBICORE_HW_POINTER_IDS"));
    public final ArrayList a = new ArrayList();
    public int b = 0;
    public final long[] c = new long[10];

    public static boolean a(long j) {
        return j == 1 || j == 3 || j == 2 || j == 5;
    }

    public final boolean b(int i) {
        int i2 = 0;
        while (true) {
            ArrayList arrayList = this.a;
            if (i2 >= arrayList.size()) {
                return true;
            }
            if (((Pointer) arrayList.get(i2)).getLocalId() == i) {
                return false;
            }
            i2++;
        }
    }

    public final int c(int i) {
        long jNanoTime = System.nanoTime();
        int i2 = -1;
        while (i < 10) {
            if (b(i)) {
                long j = this.c[i];
                if (j == 0 || jNanoTime - j >= 0) {
                    return i;
                }
                if (i2 < 0) {
                    i2 = i;
                }
            }
            i++;
        }
        return i2;
    }

    public Pointer get(int i) {
        return (Pointer) this.a.get(i);
    }

    public int getPointerIndex(long j) {
        ArrayList arrayList;
        int i;
        int iC;
        int i2;
        int i3 = 0;
        while (true) {
            arrayList = this.a;
            if (i3 >= arrayList.size()) {
                i3 = -1;
                break;
            }
            if (((Pointer) arrayList.get(i3)).getId() == j) {
                break;
            }
            i3++;
        }
        if (i3 != -1) {
            return i3;
        }
        if (arrayList.size() >= 10) {
            return -1;
        }
        boolean z = d;
        if (!z) {
            if (j == -1 || j == -2 || j == 0) {
                i = 0;
            } else if (j == 4) {
                i = 1;
            } else if (j == 1) {
                i = 2;
            } else if (j == 3) {
                i = 3;
            } else {
                i = j == 5 ? 4 : -1;
            }
            if (i < 0) {
                int i4 = 0;
                while (true) {
                    if (i4 >= 5) {
                        iC = -1;
                        break;
                    }
                    int i5 = this.b;
                    int i6 = i5 + 5;
                    this.b = (i5 + 1) % 5;
                    if (b(i6)) {
                        iC = i6;
                        break;
                    }
                    i4++;
                }
                if (iC < 0) {
                    iC = 0;
                    while (true) {
                        if (iC >= 5) {
                            iC = -1;
                            break;
                        }
                        if (b(iC)) {
                            break;
                        }
                        iC++;
                    }
                }
            } else if (!b(i)) {
                int i7 = 0;
                while (true) {
                    if (i7 >= 5) {
                        i2 = -1;
                        break;
                    }
                    int i8 = this.b;
                    i2 = i8 + 5;
                    this.b = (i8 + 1) % 5;
                    if (b(i2)) {
                        break;
                    }
                    i7++;
                }
                if (i2 < 0) {
                    i = 0;
                    while (true) {
                        if (i >= 10) {
                            iC = -1;
                            break;
                        }
                        if (b(i)) {
                            iC = i;
                            break;
                        } else {
                            i++;
                        }
                    }
                } else {
                    iC = i2;
                }
            } else {
                iC = i;
            }
        } else if (a(j)) {
            iC = b(0) ? 0 : c(1);
        } else if (j == -1 || j == -2 || j == 0 || j == 4410113 || (iC = c(1)) < 0) {
            iC = c(0);
        }
        if (iC == -1) {
            throw new AssertionError("pointers.size() < MAX_POINTERS implies that a local id is available");
        }
        Pointer pointer = new Pointer(j, iC);
        if (z && a(j) && iC == 0 && !arrayList.isEmpty()) {
            arrayList.add(0, pointer);
            return 0;
        }
        arrayList.add(pointer);
        return arrayList.size() - 1;
    }

    public int update(MotionEvent.PointerProperties[] pointerPropertiesArr, MotionEvent.PointerCoords[] pointerCoordsArr) {
        ArrayList arrayList;
        float f;
        float f2;
        int size = this.a.size();
        int i = 0;
        while (true) {
            arrayList = this.a;
            if (i >= size) {
                break;
            }
            Pointer pointer = (Pointer) arrayList.get(i);
            long id = pointer.getId();
            pointerPropertiesArr[i].id = pointer.getLocalId();
            Point point = pointer.getPoint();
            MotionEvent.PointerCoords pointerCoords = pointerCoordsArr[i];
            int x = point.getX();
            int i2 = 0;
            while (true) {
                if (i2 >= 16) {
                    boolean z = h.a;
                    f = x;
                    break;
                }
                if (h.c[i2] && h.b[i2] == id) {
                    if (!h.f[i2]) {
                        f = x + (h.d[i2] * h.o);
                        break;
                    }
                    f = h.g[i2];
                    break;
                }
                i2++;
            }
            pointerCoords.x = f;
            MotionEvent.PointerCoords pointerCoords2 = pointerCoordsArr[i];
            int y = point.getY();
            int i3 = 0;
            while (true) {
                if (i3 >= 16) {
                    boolean z2 = h.a;
                    f2 = y;
                    break;
                }
                if (h.c[i3] && h.b[i3] == id) {
                    if (!h.f[i3]) {
                        f2 = y + (h.e[i3] * h.p);
                        break;
                    }
                    f2 = h.h[i3];
                    break;
                }
                i3++;
            }
            pointerCoords2.y = f2;
            pointerCoordsArr[i].pressure = pointer.getPressure();
            i++;
        }
        for (int size2 = arrayList.size() - 1; size2 >= 0; size2--) {
            Pointer pointer2 = (Pointer) arrayList.get(size2);
            if (pointer2.isUp()) {
                int localId = pointer2.getLocalId();
                if (localId >= 0 && localId < 10) {
                    this.c[localId] = System.nanoTime();
                }
                long id2 = pointer2.getId();
                int i4 = 0;
                while (true) {
                    if (i4 >= 16) {
                        boolean z3 = h.a;
                        break;
                    }
                    boolean[] zArr = h.c;
                    if (zArr[i4] && h.b[i4] == id2) {
                        zArr[i4] = false;
                        h.d[i4] = 0.0f;
                        h.e[i4] = 0.0f;
                        h.f[i4] = false;
                        h.g[i4] = 0.0f;
                        h.h[i4] = 0.0f;
                        break;
                    }
                    i4++;
                }
                arrayList.remove(size2);
            }
        }
        return size;
    }
}
