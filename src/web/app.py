import os
import multiprocessing
import csv
import os
from datetime import datetime
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from src.sequential.sequential_scan import sequential_scan
from src.parallel.parallel_scan import parallel_scan
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

abort_scan = False

CPU_CORES = multiprocessing.cpu_count()

def is_aborted():
    global abort_scan
    return abort_scan

def error_response(message):
    return jsonify({
        "error": True,
        "message": message
    }), 400

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/scan", methods=["POST"])
def scan():
    data = request.get_json()
    target_ip = data.get("target_ip")
    start_port = data.get("start_port")
    end_port = data.get("end_port")
    mode = data.get("mode")

    if not target_ip:
        return error_response("Target IP address is required.")

    if start_port is None or end_port is None:
        return error_response("Both start port and end port are required.")

    try:
        start_port = int(start_port)
        end_port = int(end_port)
    except ValueError:
        return error_response("Port values must be valid integers.")

    if start_port < 1 or end_port < 1:
        return error_response("Port numbers must be greater than 0.")

    if start_port > end_port:
        return error_response("Start port cannot be greater than end port.")

    if end_port > 65535:
        return error_response("Port number cannot exceed 65535.")

    global abort_scan
    abort_scan = False
    data = request.get_json()

    target_ip = data.get("target_ip")
    start_port = int(data.get("start_port"))
    end_port = int(data.get("end_port"))
    mode = data.get("mode")

    # -------- NORMAL SCANS --------
    if mode == "sequential":
        open_ports, duration = sequential_scan(target_ip, start_port, end_port)

        return jsonify({
            "mode": "sequential",
            "open_ports": open_ports,
            "time_taken": round(duration, 2)
        })

    if mode == "parallel":
        open_ports, duration = parallel_scan(target_ip, start_port, end_port)

        return jsonify({
            "mode": "parallel",
            "open_ports": open_ports,
            "time_taken": round(duration, 2)
        })

    # -------- BENCHMARK MODE --------
    if mode == "benchmark":
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Define paths FIRST (always)
        csv_path = f"src/web/benchmark_results/result{timestamp}.csv"
        graph_path = f"src/web/benchmark_results/result_graphs/result{timestamp}.png"

        # -------- Phase 1: Sequential --------
        seq_ports, seq_time = sequential_scan(
            target_ip, start_port, end_port, abort_flag=is_aborted
        )

        if abort_scan:
            return jsonify({
                "mode": "benchmark",
                "aborted": True,
                "cpu_cores": CPU_CORES
            })

        # -------- Phase 2: Parallel --------
        par_ports, par_time = parallel_scan(
            target_ip, start_port, end_port, abort_flag=is_aborted
        )

        if abort_scan:
            return jsonify({
                "mode": "benchmark",
                "aborted": True,
                "cpu_cores": CPU_CORES
            })

        # -------- Analysis --------
        speedup = round(seq_time / par_time, 2) if par_time > 0 else 0

        # -------- Save CSV --------
        os.makedirs("src/web/benchmark_results", exist_ok=True)
        os.makedirs("src/web/benchmark_results/result_graphs", exist_ok=True)
        P = 0.95
        amdahl_speedup = 1 / ((1 - P) + (P / CPU_CORES))
        with open(csv_path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                "mode",
                "ports_scanned",
                "time_seconds",
                "cpu_cores",
                "speedup",
                "amdahl_speedup"
            ])

            writer.writerow([
                "sequential",
                end_port - start_port + 1,
                round(seq_time, 2),
                CPU_CORES,
                "1.00",
                "1.00"
            ])

            writer.writerow([
                "parallel",
                end_port - start_port + 1,
                round(par_time, 2),
                CPU_CORES,
                speedup,
                round(amdahl_speedup, 2)
            ])


        # -------- Save Graph --------
        plt.figure(figsize=(6, 4))
        plt.bar(["Sequential", "Parallel"], [seq_time, par_time])
        plt.ylabel("Time (seconds)")
        plt.title("Benchmark Comparison")
        plt.tight_layout()
        plt.savefig(graph_path)
        plt.close()

        return jsonify({
            "mode": "benchmark",
            "sequential_time": round(seq_time, 2),
            "parallel_time": round(par_time, 2),
            "speedup": speedup,
            "amdahl_speedup": round(amdahl_speedup, 2),
            "cpu_cores": CPU_CORES,
            "csv_file": os.path.basename(csv_path),
            "graph_file": os.path.basename(graph_path)
        })




@app.route("/stop", methods=["POST"])
def stop_scan():
    global abort_scan
    abort_scan = True
    return jsonify({"status": "aborting"})

if __name__ == "__main__":
    app.run(debug=True)