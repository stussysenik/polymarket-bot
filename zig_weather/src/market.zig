const std = @import("std");

pub const ParseError = error{
    InvalidJson,
    RootMustBeObject,
    MissingOrderbook,
    InvalidSide,
    InvalidLevel,
    InvalidPrice,
};

pub const NormalizedMarket = struct {
    ticker: []const u8,
    best_yes_bid: u8,
    best_no_bid: u8,
    implied_yes_ask: u8,
    implied_no_ask: u8,
    spread_yes: i16,

    pub fn deinit(self: *NormalizedMarket, allocator: std.mem.Allocator) void {
        allocator.free(self.ticker);
        self.* = undefined;
    }
};

pub fn parseSnapshot(
    allocator: std.mem.Allocator,
    snapshot_json: []const u8,
) ParseError!NormalizedMarket {
    var parsed = std.json.parseFromSlice(std.json.Value, allocator, snapshot_json, .{}) catch {
        return ParseError.InvalidJson;
    };
    defer parsed.deinit();

    const root = parsed.value;
    if (root != .object) return ParseError.RootMustBeObject;

    const root_obj = root.object;
    const ticker = if (root_obj.get("ticker")) |ticker_val|
        try cloneTicker(allocator, ticker_val)
    else
        allocator.dupe(u8, "UNKNOWN") catch return ParseError.InvalidJson;

    var market = NormalizedMarket{
        .ticker = ticker,
        .best_yes_bid = 0,
        .best_no_bid = 0,
        .implied_yes_ask = 100,
        .implied_no_ask = 100,
        .spread_yes = 100,
    };
    errdefer market.deinit(allocator);

    const book_obj = if (root_obj.get("orderbook")) |book_val| blk: {
        if (book_val != .object) return ParseError.MissingOrderbook;
        break :blk book_val.object;
    } else root_obj;

    const yes_val = book_obj.get("yes") orelse return ParseError.MissingOrderbook;
    const no_val = book_obj.get("no") orelse return ParseError.MissingOrderbook;

    const best_yes = try bestBidPrice(yes_val);
    const best_no = try bestBidPrice(no_val);

    market.best_yes_bid = best_yes;
    market.best_no_bid = best_no;
    market.implied_yes_ask = complement(best_no);
    market.implied_no_ask = complement(best_yes);
    market.spread_yes = @as(i16, @intCast(market.implied_yes_ask)) - @as(i16, @intCast(best_yes));

    return market;
}

fn cloneTicker(allocator: std.mem.Allocator, ticker_val: std.json.Value) ParseError![]const u8 {
    if (ticker_val != .string) return ParseError.InvalidJson;
    return allocator.dupe(u8, ticker_val.string) catch return ParseError.InvalidJson;
}

fn bestBidPrice(side_val: std.json.Value) ParseError!u8 {
    if (side_val != .array) return ParseError.InvalidSide;

    var best: u8 = 0;
    for (side_val.array.items) |level| {
        if (level != .array or level.array.items.len == 0) return ParseError.InvalidLevel;
        const price = try valueToPrice(level.array.items[0]);
        if (price > best) best = price;
    }
    return best;
}

fn valueToPrice(v: std.json.Value) ParseError!u8 {
    const raw_price: i64 = switch (v) {
        .integer => |n| n,
        .float => |f| @as(i64, @intFromFloat(f)),
        .number_string => |s| std.fmt.parseInt(i64, s, 10) catch return ParseError.InvalidPrice,
        .string => |s| std.fmt.parseInt(i64, s, 10) catch return ParseError.InvalidPrice,
        else => return ParseError.InvalidPrice,
    };

    if (raw_price < 0 or raw_price > 100) return ParseError.InvalidPrice;
    return @as(u8, @intCast(raw_price));
}

fn complement(bid: u8) u8 {
    return 100 - bid;
}

test "parse snapshot with orderbook object computes implied asks" {
    const json =
        \\{
        \\  "ticker": "KXHIGHNY-20260221-B85",
        \\  "orderbook": {
        \\    "yes": [[35, 10], [20, 5]],
        \\    "no": [[60, 8], [40, 4]]
        \\  }
        \\}
    ;

    var market = try parseSnapshot(std.testing.allocator, json);
    defer market.deinit(std.testing.allocator);

    try std.testing.expectEqualStrings("KXHIGHNY-20260221-B85", market.ticker);
    try std.testing.expectEqual(@as(u8, 35), market.best_yes_bid);
    try std.testing.expectEqual(@as(u8, 60), market.best_no_bid);
    try std.testing.expectEqual(@as(u8, 40), market.implied_yes_ask);
    try std.testing.expectEqual(@as(i16, 5), market.spread_yes);
}

test "parse snapshot without orderbook wrapper is supported" {
    const json =
        \\{
        \\  "ticker": "KXHIGHNY-20260221-B85",
        \\  "yes": [[30, 10]],
        \\  "no": [[50, 8]]
        \\}
    ;

    var market = try parseSnapshot(std.testing.allocator, json);
    defer market.deinit(std.testing.allocator);

    try std.testing.expectEqual(@as(u8, 50), market.implied_yes_ask);
    try std.testing.expectEqual(@as(u8, 70), market.implied_no_ask);
}

test "missing yes/no is rejected" {
    const bad_json =
        \\{
        \\  "ticker": "KXHIGHNY-20260221-B85",
        \\  "orderbook": {
        \\    "yes": [[30, 10]]
        \\  }
        \\}
    ;

    try std.testing.expectError(
        ParseError.MissingOrderbook,
        parseSnapshot(std.testing.allocator, bad_json),
    );
}

test "invalid price above 100 is rejected" {
    const bad_json =
        \\{
        \\  "ticker": "KXHIGHNY-20260221-B85",
        \\  "orderbook": {
        \\    "yes": [[101, 10]],
        \\    "no": [[20, 8]]
        \\  }
        \\}
    ;

    try std.testing.expectError(
        ParseError.InvalidPrice,
        parseSnapshot(std.testing.allocator, bad_json),
    );
}
