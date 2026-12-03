mkdir -p ./result/plots

for platform in ("twitch", "tiktok"):
    $PLATFORM = platform
    # xonsh 1_download.xsh
    xonsh 2_unzip.xsh
    pypy3 3_import.py
    pypy3 4_aggregate.py
    pypy3 5_analyze.py
    xonsh 6_graph.xsh
    pypy3 7_enforcement.py
    if platform == "tiktok":
        pypy3 8_estimate_world.py --baseline-only
    else:
        pypy3 8_estimate_world.py
    xonsh 9_graph_esimate_world.xsh
    pypy3 10_max_delay.py
    pypy3 11_world_delta_l.py > @(f"{platform}_world_delta_l.txt")
    for suffix in ("daily_counts.csv", "result.csv", "result_summary.csv", "enforcement.csv", "world_t.csv", "world_delta_l.txt"):
        cp @(f"{platform}_{suffix}") ./result
    cp plots/@(platform)_* ./result/plots
