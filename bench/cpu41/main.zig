const std = @import("std");
const posix = std.posix;

fn prime(n: u64) bool {
    var d: u64 = 2;
    while (d <= n / d) : (d += 1) {
        if (n % d == 0) return false;
    }
    return n >= 2;
}

pub fn main() !void {
    var args = std.process.args();
    _ = args.skip();
    const task = args.next().?;
    const arg = args.next().?;
    const out = std.io.getStdOut().writer();
    if (std.mem.eql(u8, task, "primes")) {
        const end = try std.fmt.parseUnsigned(u64, arg, 10);
        var found: u64 = 0;
        for (0..end) |i| found += @intFromBool(prime(i));
        try out.print("{d}\n", .{found});
        return;
    }
    const f = try std.fs.cwd().openFile(arg, .{});
    defer f.close();
    const mapping = try posix.mmap(null, try f.getEndPos(), posix.PROT.READ, .{ .TYPE = .PRIVATE }, f.handle, 0);
    defer posix.munmap(mapping);
    const data: []const u8 = mapping;
    var lines: u64 = 0;
    if (std.mem.eql(u8, task, "delimiters")) {
        var commas: u64 = 0;
        for (data) |c| {
            commas += @intFromBool(c == 44);
            lines += @intFromBool(c == 10);
        }
        try out.print("{d} {d}\n", .{ commas, lines });
        return;
    }
    if (std.mem.eql(u8, task, "lines")) {
        for (data) |c| lines += @intFromBool(c == 10);
        try out.print("{d}\n", .{lines});
        return;
    }
    var words: u64 = 0;
    var gap = true;
    for (data) |c| {
        lines += @intFromBool(c == 10);
        const ws = (c >= 9 and c <= 13) or c == 32;
        words += @intFromBool(!ws and gap);
        gap = ws;
    }
    try out.print("{d} {d} {d}\n", .{ lines, words, data.len });
}
