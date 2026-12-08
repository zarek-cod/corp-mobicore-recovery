// Export pseudocode, incoming references and a one-hop call graph for a selected function.
//@category MobiCore

import java.io.PrintWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Comparator;

import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;
import ghidra.program.model.symbol.Reference;

public class GhidraFunctionEvidence extends GhidraScript {
    @Override
    protected void run() throws Exception {
        String[] arguments = getScriptArgs();
        Path prefix = Path.of(arguments[0]);
        Address address = toAddr(arguments[1]);
        Function function = getFunctionContaining(address);
        if (function == null) {
            disassemble(address);
            function = createFunction(address, null);
        }
        if (function == null) {
            throw new IllegalStateException("No function at " + address);
        }
        DecompInterface decompiler = new DecompInterface();
        try {
            if (!decompiler.openProgram(currentProgram)) {
                throw new IllegalStateException(decompiler.getLastMessage());
            }
            DecompileResults result = decompiler.decompileFunction(function, 25, monitor);
            if (!result.decompileCompleted() || result.getDecompiledFunction() == null) {
                throw new IllegalStateException(result.getErrorMessage());
            }
            Files.writeString(Path.of(prefix + ".c"),
                "/* Ghidra pseudocode. Source artifact: " + currentProgram.getName() + " */\n"
                    + result.getDecompiledFunction().getC(), StandardCharsets.UTF_8);
        } finally {
            decompiler.dispose();
        }
        try (PrintWriter out = new PrintWriter(Files.newBufferedWriter(Path.of(prefix + ".txt")))) {
            out.printf("Program %s%nSHA-256 %s%nProcedure %s %s%n",
                currentProgram.getName(), currentProgram.getExecutableSHA256(),
                function.getEntryPoint(), function.getName());
            out.printf("Recognized functions %d%n", currentProgram.getFunctionManager().getFunctionCount());
            for (Reference ref : getReferencesTo(function.getEntryPoint())) {
                out.printf("Reference %s %s%n", ref.getFromAddress(), ref.getReferenceType());
            }
            for (Function called : function.getCalledFunctions(monitor).stream()
                    .sorted(Comparator.comparing(Function::getEntryPoint)).toList()) {
                out.printf("Call %s -> %s %s%n", function.getEntryPoint(), called.getEntryPoint(), called.getName());
            }
        }
    }
}
