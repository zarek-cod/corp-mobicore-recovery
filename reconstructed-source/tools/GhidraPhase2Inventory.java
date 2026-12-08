// Export the function index and bounded native cross-references as tab-separated evidence.
//@category MobiCore

import java.io.PrintWriter;
import java.nio.file.Files;
import java.nio.file.Path;

import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;
import ghidra.program.model.symbol.Reference;

public class GhidraPhase2Inventory extends GhidraScript {
    @Override
    protected void run() throws Exception {
        String[] arguments = getScriptArgs();
        Path output = Path.of(arguments[0]);
        try (PrintWriter out = new PrintWriter(Files.newBufferedWriter(output))) {
            out.printf("artifact\t%s\t%s%n", currentProgram.getName(), currentProgram.getExecutableSHA256());
            out.println("kind\taddress\tname\tdetail");
            for (Function function : currentProgram.getFunctionManager().getFunctions(true)) {
                monitor.checkCancelled();
                out.printf("function\t%s\t%s\t%d%n", function.getEntryPoint(), function.getName(true),
                    function.getBody().getNumAddresses());
            }
            for (int index = 1; index < arguments.length; index++) {
                Address address = toAddr(arguments[index]);
                Function function = getFunctionContaining(address);
                if (function != null) {
                    for (Function callee : function.getCalledFunctions(monitor)) {
                        out.printf("call\t%s\t%s\t%s%n", function.getEntryPoint(), callee.getName(true), callee.getEntryPoint());
                    }
                }
                for (Reference reference : getReferencesTo(address)) {
                    var caller = getFunctionContaining(reference.getFromAddress());
                    out.printf("xref\t%s\t%s\t%s %s%n", address, caller == null ? "" : caller.getName(true),
                        reference.getFromAddress(), reference.getReferenceType());
                }
            }
        }
    }
}
