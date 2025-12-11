using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Text;
using System.Linq;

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

    public int ComputeTotalPathsOut() {
        Dictionary<string, int> cache = new();
        cache.Add("out", 1);
        return ComputeTotalPathsFrom("you", cache);
    }

    private int ComputeTotalPathsFrom(string src, Dictionary<string, int> cache) {
        if (cache.ContainsKey(src)) {
            return cache[src];
        }
        // If the graph contains cycles, this will cause a stack overflow, or more precisely, a stack memory exhaustion.
        int discoveredPaths = 0;
        foreach (var peer in NextDevices[src]) {
            discoveredPaths += ComputeTotalPathsFrom(peer, cache);
        }
        cache[src] = discoveredPaths;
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
        int numPaths = solver.ComputeTotalPathsOut();
        Console.WriteLine($"Total number of paths from 'you' to 'out': {numPaths}");
    }
}
