using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Text;
using System.Linq;

class PathCounts {
    private long numBoth, numOnlyDac, numOnlyFft, numNeither;

    public PathCounts() {
        numBoth = numOnlyDac = numOnlyFft = numNeither = 0;
    }

    public static PathCounts NewOut() {
        PathCounts counts = new();
        counts.numNeither = 1;
        return counts;
    }

    // TODO: Implement proper operator!
    public void AddAssign(PathCounts that) {
        this.numBoth += that.numBoth;
        this.numOnlyDac += that.numOnlyDac;
        this.numOnlyFft += that.numOnlyFft;
        this.numNeither += that.numNeither;
    }

    public void MarkFft() {
        numBoth += numOnlyDac;
        numOnlyDac = 0;
        numOnlyFft += numNeither;
        numNeither = 0;
    }

    public void MarkDac() {
        numBoth += numOnlyFft;
        numOnlyFft = 0;
        numOnlyDac += numNeither;
        numNeither = 0;
    }

    public long GetRelevant() {
        return numBoth;
    }

    public string ToString() {
        return $"numBoth={numBoth}, numOnlyDac={numOnlyDac}, numOnlyFft={numOnlyFft}, numNeither={numNeither}";
    }
}

class Solver {
    private Dictionary<string, string[]> NextDevices = new();

    public Solver() {
    }

    public void ParseLine(string line) {
        // line is something like "ccc: ddd eee fff".
        string[] sides = line.Split(": ");
        string device = sides[0];
        NextDevices.Add(device, sides[1].Split(' '));
    }

    public long ComputeRelevantPaths() {
        Dictionary<string, PathCounts> cache = new();
        cache.Add("out", PathCounts.NewOut());
        return ComputeRelevantPathsFrom("svr", cache).GetRelevant();
    }

    private PathCounts ComputeRelevantPathsFrom(string src, Dictionary<string, PathCounts> cache) {
        if (cache.ContainsKey(src)) {
            return cache[src];
        }
        // If the graph contains cycles, this will cause a stack overflow, or more precisely, a stack memory exhaustion.
        PathCounts discoveredPaths = new();
        foreach (var peer in NextDevices[src]) {
            discoveredPaths.AddAssign(ComputeRelevantPathsFrom(peer, cache));
        }
        if (src == "fft") {
            discoveredPaths.MarkFft();
        }
        if (src == "dac") {
            discoveredPaths.MarkDac();
        }
        cache[src] = discoveredPaths;
        Console.WriteLine($"{src} sees {discoveredPaths.ToString()}");
        return discoveredPaths;
    }

    static void Main(string[] args) {
        string filename = "input";
        if (args.Length > 0) {
            filename = args[0];
        }
        Solver solver = new();
        using (StreamReader sr = new StreamReader(filename)) {
            string line;
            while ((line = sr.ReadLine()) != null) {
                solver.ParseLine(line);
            }
        }
        long numPaths = solver.ComputeRelevantPaths();
        Console.WriteLine($"Number of paths from 'svr' to 'out' via 'dac' and 'fft' in some order: {numPaths}");
    }
}
