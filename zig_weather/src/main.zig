const std = @import("std");
const core = @import("core");
const market = @import("market");

pub fn main() !void {
    var gpa = std.heap.GeneralPurposeAllocator(.{}){};
    defer _ = gpa.deinit();
    const allocator = gpa.allocator();

    const argv = try std.process.argsAlloc(allocator);
    defer std.process.argsFree(allocator, argv);

    const stdout = std.fs.File.stdout().deprecatedWriter();

    if (argv.len <= 1) {
        try printUsage(stdout);
        return;
    }

    run(allocator, argv[1..], stdout) catch |err| {
        try stdout.print("error: {s}\n", .{@errorName(err)});
        try printUsage(stdout);
        return err;
    };
}

pub fn run(
    allocator: std.mem.Allocator,
    args: []const []const u8,
    writer: anytype,
) !void {
    if (args.len < 3 or args.len > 5) return error.InvalidArgs;

    const snapshot_path = args[0];
    const observation = try parseF64(args[1]);
    const threshold = try parseF64(args[2]);
    const min_edge_cents = if (args.len >= 4) try parseF64(args[3]) else 0.0;
    const fee_bps = if (args.len >= 5) try parseU16(args[4]) else 0;

    const snapshot = try std.fs.cwd().readFileAlloc(allocator, snapshot_path, 1024 * 1024);
    defer allocator.free(snapshot);

    var normalized = try market.parseSnapshot(allocator, snapshot);
    defer normalized.deinit(allocator);

    const decision = try core.evaluate(.{
        .threshold = threshold,
        .observation = observation,
        .best_yes_bid = normalized.best_yes_bid,
        .implied_yes_ask = normalized.implied_yes_ask,
        .fee_bps = fee_bps,
        .min_edge_cents = min_edge_cents,
    });

    try writer.print(
        "{{\"ticker\":\"{s}\",\"action\":\"{s}\",\"fair_value_cents\":{d:.2},\"buy_edge_cents\":{d:.4},\"sell_edge_cents\":{d:.4},\"best_yes_bid\":{d},\"implied_yes_ask\":{d}}}\n",
        .{
            normalized.ticker,
            actionLabel(decision.action),
            decision.fair_value_cents,
            decision.buy_edge_cents,
            decision.sell_edge_cents,
            normalized.best_yes_bid,
            normalized.implied_yes_ask,
        },
    );
}

fn parseF64(raw: []const u8) error{InvalidNumber}!f64 {
    return std.fmt.parseFloat(f64, raw) catch error.InvalidNumber;
}

fn parseU16(raw: []const u8) error{InvalidNumber}!u16 {
    return std.fmt.parseInt(u16, raw, 10) catch error.InvalidNumber;
}

fn actionLabel(action: core.Action) []const u8 {
    return switch (action) {
        .hold => "hold",
        .buy_yes => "buy_yes",
        .sell_yes => "sell_yes",
    };
}

fn printUsage(writer: anytype) !void {
    try writer.print(
        "usage: superflower-weather <snapshot.json> <observation> <threshold> [min_edge_cents] [fee_bps]\n",
        .{},
    );
}

test "run emits deterministic buy_yes output" {
    const file_name = "zig_weather_snapshot_buy_yes.json";
    const snapshot =
        \\{
        \\  "ticker": "KXHIGHNY-20260221-B85",
        \\  "orderbook": {
        \\    "yes": [[30, 10]],
        \\    "no": [[80, 8]]
        \\  }
        \\}
    ;

    std.fs.cwd().deleteFile(file_name) catch {};
    defer std.fs.cwd().deleteFile(file_name) catch {};
    try std.fs.cwd().writeFile(.{ .sub_path = file_name, .data = snapshot });

    var out_buffer: [512]u8 = undefined;
    var out_stream = std.io.fixedBufferStream(&out_buffer);

    try run(
        std.testing.allocator,
        &[_][]const u8{ file_name, "90.0", "85.0", "1.0", "0" },
        out_stream.writer(),
    );

    const out = out_stream.getWritten();
    try std.testing.expect(std.mem.indexOf(u8, out, "\"action\":\"buy_yes\"") != null);
    try std.testing.expect(std.mem.indexOf(u8, out, "\"ticker\":\"KXHIGHNY-20260221-B85\"") != null);
}

test "run rejects invalid args" {
    var out_buffer: [64]u8 = undefined;
    var out_stream = std.io.fixedBufferStream(&out_buffer);

    try std.testing.expectError(
        error.InvalidArgs,
        run(std.testing.allocator, &[_][]const u8{"only-one-arg"}, out_stream.writer()),
    );
}

test "run rejects invalid numeric input" {
    const file_name = "zig_weather_snapshot_numbers.json";
    const snapshot =
        \\{
        \\  "ticker": "KXHIGHNY-20260221-B85",
        \\  "yes": [[10, 10]],
        \\  "no": [[10, 8]]
        \\}
    ;

    std.fs.cwd().deleteFile(file_name) catch {};
    defer std.fs.cwd().deleteFile(file_name) catch {};
    try std.fs.cwd().writeFile(.{ .sub_path = file_name, .data = snapshot });

    var out_buffer: [64]u8 = undefined;
    var out_stream = std.io.fixedBufferStream(&out_buffer);

    try std.testing.expectError(
        error.InvalidNumber,
        run(
            std.testing.allocator,
            &[_][]const u8{ file_name, "bad", "85" },
            out_stream.writer(),
        ),
    );
}
