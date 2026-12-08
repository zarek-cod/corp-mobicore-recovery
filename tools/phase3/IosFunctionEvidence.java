// Export selected instruction context and native procedures from a local PE.
//@category MobiCore

import java.io.PrintWriter;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Comparator;
import java.util.LinkedHashSet;

import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.Instruction;
import ghidra.program.model.symbol.Reference;

public class IosFunctionEvidence extends GhidraScript {
    @Override
    protected void run() throws Exception {
        String[] args = getScriptArgs();
        if (args.length < 2) {
            throw new IllegalArgumentException("Expected an output path and one or more virtual addresses");
        }

        DecompInterface decompiler = new DecompInterface();
        try (PrintWriter out = new PrintWriter(Files.newBufferedWriter(Path.of(args[0])))) {
            if (!decompiler.openProgram(currentProgram)) {
                throw new IllegalStateException(decompiler.getLastMessage());
            }
            out.printf("%s%nSHA-256 %s%n", currentProgram.getName(), currentProgram.getExecutableSHA256());
            var functions = new LinkedHashSet<Function>();

            for (int i = 1; i < args.length; i++) {
                Address address = toAddr(args[i]);
                out.printf("%nAddress %s%n", address);
                Instruction instruction = currentProgram.getListing().getInstructionContaining(address);
                if (instruction != null) {
                    out.printf("Instruction %s %s%n", instruction.getAddress(), instruction);
                }
                Function containing = getFunctionContaining(address);
                if (containing != null) {
                    functions.add(containing);
                }
                for (Reference ref : getReferencesTo(address)) {
                    out.printf("Reference %s %s%n", ref.getFromAddress(), ref.getReferenceType());
                    Function source = getFunctionContaining(ref.getFromAddress());
                    if (source != null) {
                        functions.add(source);
                    }
                }
            }

            for (Function function : functions) {
                monitor.checkCancelled();
                out.printf("%nProcedure %s %s%n", function.getEntryPoint(), function.getName());
                for (Reference ref : getReferencesTo(function.getEntryPoint())) {
                    out.printf("Reference %s %s%n", ref.getFromAddress(), ref.getReferenceType());
                }
                for (Function called : function.getCalledFunctions(monitor).stream()
                        .sorted(Comparator.comparing(Function::getEntryPoint)).toList()) {
                    out.printf("Call %s %s%n", called.getEntryPoint(), called.getName());
                }
                DecompileResults result = decompiler.decompileFunction(function, 30, monitor);
                if (result.decompileCompleted() && result.getDecompiledFunction() != null) {
                    out.println(result.getDecompiledFunction().getC());
                } else {
                    out.println(result.getErrorMessage());
                }
            }
        } finally {
            decompiler.dispose();
        }
    }
}
