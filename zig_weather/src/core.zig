const std = @import("std");

pub const SignalError = error{
    InvalidPrice,
    InvalidFeeBps,
    InvalidThreshold,
};

pub const Action = enum {
    hold,
    buy_yes,
    sell_yes,
};

pub const DecisionInput = struct {
    threshold: f64,
    observation: f64,
    best_yes_bid: u8,
    implied_yes_ask: u8,
    fee_bps: u16 = 0,
    min_edge_cents: f64 = 0,
};

pub const Decision = struct {
    action: Action,
    fair_value_cents: f64,
    buy_edge_cents: f64,
    sell_edge_cents: f64,
};

pub fn evaluate(input: DecisionInput) SignalError!Decision {
    if (!std.math.isFinite(input.threshold)) return SignalError.InvalidThreshold;
    if (!std.math.isFinite(input.observation)) return SignalError.InvalidThreshold;
    if (input.fee_bps > 10_000) return SignalError.InvalidFeeBps;

    if (input.best_yes_bid > 100 or input.implied_yes_ask > 100) {
        return SignalError.InvalidPrice;
    }

    const fair: f64 = if (input.observation >= input.threshold) 100.0 else 0.0;
    const bid = @as(f64, @floatFromInt(input.best_yes_bid));
    const ask = @as(f64, @floatFromInt(input.implied_yes_ask));
    const fee_multiplier = @as(f64, @floatFromInt(input.fee_bps)) / 10_000.0;

    const buy_fee = ask * fee_multiplier;
    const sell_fee = bid * fee_multiplier;

    const buy_edge = fair - ask - buy_fee;
    const sell_edge = bid - fair - sell_fee;

    var action: Action = .hold;
    if (buy_edge >= input.min_edge_cents) {
        action = .buy_yes;
    } else if (sell_edge >= input.min_edge_cents) {
        action = .sell_yes;
    }

    return Decision{
        .action = action,
        .fair_value_cents = fair,
        .buy_edge_cents = buy_edge,
        .sell_edge_cents = sell_edge,
    };
}

test "buy_yes when weather observation implies fair 100 and edge is positive" {
    const decision = try evaluate(.{
        .threshold = 85.0,
        .observation = 90.2,
        .best_yes_bid = 15,
        .implied_yes_ask = 20,
        .fee_bps = 100,
        .min_edge_cents = 1.0,
    });

    try std.testing.expectEqual(Action.buy_yes, decision.action);
    try std.testing.expectEqual(@as(f64, 100.0), decision.fair_value_cents);
}

test "sell_yes when fair is 0 and yes bid is rich" {
    const decision = try evaluate(.{
        .threshold = 85.0,
        .observation = 70.0,
        .best_yes_bid = 40,
        .implied_yes_ask = 60,
        .fee_bps = 50,
        .min_edge_cents = 1.0,
    });

    try std.testing.expectEqual(Action.sell_yes, decision.action);
    try std.testing.expectEqual(@as(f64, 0.0), decision.fair_value_cents);
}

test "hold when no edge after fees" {
    const decision = try evaluate(.{
        .threshold = 85.0,
        .observation = 85.0,
        .best_yes_bid = 95,
        .implied_yes_ask = 99,
        .fee_bps = 200,
        .min_edge_cents = 0.5,
    });

    try std.testing.expectEqual(Action.hold, decision.action);
}

test "threshold boundary maps to fair 100" {
    const decision = try evaluate(.{
        .threshold = 85.0,
        .observation = 85.0,
        .best_yes_bid = 10,
        .implied_yes_ask = 10,
    });

    try std.testing.expectEqual(@as(f64, 100.0), decision.fair_value_cents);
}

test "invalid fee bps rejected" {
    try std.testing.expectError(SignalError.InvalidFeeBps, evaluate(.{
        .threshold = 85.0,
        .observation = 90.0,
        .best_yes_bid = 10,
        .implied_yes_ask = 10,
        .fee_bps = 10001,
    }));
}
