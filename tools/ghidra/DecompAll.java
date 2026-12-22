// Decompile every function of the EXE range in a PS1 RAM dump to one C file.
//   analyzeHeadless PROJDIR NAME -import ram.bin -loader BinaryLoader -loader-baseAddr 0x80000000
//     -processor MIPS:LE:32:default -noanalysis -scriptPath tools/ghidra -postScript DecompAll.java OUT.c LO HI
import ghidra.app.cmd.disassemble.DisassembleCommand;
import ghidra.app.cmd.function.CreateFunctionCmd;
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionIterator;
import java.io.PrintWriter;
import java.util.TreeSet;

public class DecompAll extends GhidraScript {
    public void run() throws Exception {
        String[] a = getScriptArgs();
        long lo = Long.decode(a[1]), hi = Long.decode(a[2]);
        TreeSet<Long> entries = new TreeSet<>();
        boolean afterRet = false;
        for (long p = lo; p < hi; p += 4) {
            long w = getInt(toAddr(p)) & 0xffffffffL;
            if ((w >>> 26) == 3) {
                long t = 0x80000000L | ((w & 0x3ffffffL) << 2);
                if (t >= lo && t < hi) entries.add(t);
            }
            // function pointers in tables, and prologues that follow a return
            if (w >= lo && w < hi && (w & 3) == 0) {
                long q = getInt(toAddr(w)) & 0xffffffffL;
                if ((q >>> 16) == 0x27bdL && (q & 0x8000) != 0) entries.add(w);
            }
            if ((w >>> 16) == 0x27bdL && (w & 0x8000) != 0) entries.add(p);
        }
        for (long e : entries) {
            Address ad = toAddr(e);
            new DisassembleCommand(ad, null, true).applyTo(currentProgram, monitor);
            if (getFunctionAt(ad) == null) new CreateFunctionCmd(ad).applyTo(currentProgram, monitor);
        }
        analyzeChanges(currentProgram);
        DecompInterface d = new DecompInterface();
        d.openProgram(currentProgram);
        PrintWriter o = new PrintWriter(a[0], "UTF-8");
        FunctionIterator it = currentProgram.getFunctionManager().getFunctions(true);
        int n = 0;
        while (it.hasNext()) {
            Function f = it.next();
            DecompileResults r = d.decompileFunction(f, 60, monitor);
            o.println("//==== " + f.getEntryPoint() + " size " + f.getBody().getNumAddresses());
            o.println(r.decompileCompleted() ? r.getDecompiledFunction().getC() : "// failed " + r.getErrorMessage());
            n++;
        }
        o.close();
        println("functions " + n);
    }
}
