import com.genymobile.scrcpy.control.PointersState;

public final class PointersStateTest {
    public static void main(String[] args) {
        PointersState state = new PointersState();
        check(PointersState.a(1) && PointersState.a(2) && PointersState.a(3)
                && PointersState.a(5) && !PointersState.a(4), "reserved IDs");
        check(state.getPointerIndex(3) == 0, "first index");
        check(state.get(0).getLocalId() == (PointersState.d ? 0 : 3), "preferred slot");
        check(state.getPointerIndex(3) == 0, "existing pointer reuse");
        for (int i = 0; i < 9; i++) {
            int index = state.getPointerIndex(100 + i);
            check(index == i + 1 && state.get(index).getId() == 100 + i, "allocation " + i);
        }
        check(state.getPointerIndex(200) == -1, "capacity");
        for (int i = 0; i < PointersState.MAX_POINTERS; i++) {
            check(!state.b(i), "unique slot " + i);
        }
        System.out.println("Pointer allocation passed, hardware IDs=" + PointersState.d);
    }

    private static void check(boolean expected, String description) {
        if (!expected) {
            throw new AssertionError(description);
        }
    }
}
