const std = @import("std");

pub fn build(b: *std.Build) void {
    const target = b.standardTargetOptions(.{});
    const optimize = b.standardOptimizeOption(.{});

    const core_module = b.addModule("core", .{
        .root_source_file = b.path("src/core.zig"),
        .target = target,
        .optimize = optimize,
    });
    const market_module = b.addModule("market", .{
        .root_source_file = b.path("src/market.zig"),
        .target = target,
        .optimize = optimize,
    });

    const main_module = b.createModule(.{
        .root_source_file = b.path("src/main.zig"),
        .target = target,
        .optimize = optimize,
    });
    main_module.addImport("core", core_module);
    main_module.addImport("market", market_module);

    const exe = b.addExecutable(.{
        .name = "superflower-weather",
        .root_module = main_module,
    });
    b.installArtifact(exe);

    const core_tests = b.addTest(.{
        .root_module = b.createModule(.{
            .root_source_file = b.path("src/core.zig"),
            .target = target,
            .optimize = optimize,
        }),
    });

    const market_tests = b.addTest(.{
        .root_module = b.createModule(.{
            .root_source_file = b.path("src/market.zig"),
            .target = target,
            .optimize = optimize,
        }),
    });

    const main_test_module = b.createModule(.{
        .root_source_file = b.path("src/main.zig"),
        .target = target,
        .optimize = optimize,
    });
    main_test_module.addImport("core", core_module);
    main_test_module.addImport("market", market_module);

    const main_tests = b.addTest(.{
        .root_module = main_test_module,
    });

    const run_core_tests = b.addRunArtifact(core_tests);
    const run_market_tests = b.addRunArtifact(market_tests);
    const run_main_tests = b.addRunArtifact(main_tests);

    const test_step = b.step("test", "Run Zig weather tests");
    test_step.dependOn(&run_core_tests.step);
    test_step.dependOn(&run_market_tests.step);
    test_step.dependOn(&run_main_tests.step);
}
