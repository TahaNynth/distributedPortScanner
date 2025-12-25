# Distributed Port Scanner – Parallel & Distributed Computing Project

This project is a web-based parallel and distributed port scanning system developed as part of a Parallel and Distributed Computing (PDC) course, with a focus on cybersecurity applications.

The application demonstrates and compares sequential, parallel, and benchmark-based execution models using Python, Flask, and multiprocessing, while providing real-time feedback through a terminal-style web interface.

---

## Features

- Sequential port scanning as a baseline single-threaded implementation  
- Parallel port scanning using multiprocessing across available CPU cores  
- Benchmark mode that runs sequential and parallel scans back-to-back  
- Automatic calculation of execution time, observed speedup, and theoretical speedup using       Amdahl’s Law  
- Automatic generation of CSV benchmark reports and PNG performance graphs  
- User-level scan cancellation where aborted scans discard results  
- Terminal-style ParrotOS-inspired black and green interface  
- Real-time status messages and progress indication  
- Robust frontend and backend input validation with safe error handling  

---

## Technologies Used

Python 3, Flask, multiprocessing, matplotlib (non-GUI backend), HTML, CSS, and JavaScript.

---

## Installation and Setup

Clone the repository and navigate into the project directory. Create and activate a Python virtual environment (python3 -m venv myenv), then install dependencies using the requirements.txt file (pip install -r requirements.txt). The project is compatible with Python 3.10 and above.

---

## Running the Application

From the project root, start the Flask application (python3 -m src.web.app). Once running, open a browser and navigate to http://127.0.0.1:5000 to access the web interface.

---

## Usage Instructions

Enter the target IP address, start port, and end port. Select a scan mode (Sequential, Parallel, or Benchmark) and click Start Scan. The Stop Scan button can be used to abort execution. If a scan is aborted, results are discarded and not displayed or saved.

---

## Benchmark Output

When benchmark mode completes successfully, a CSV report is saved under src/web/benchmark_results and a performance comparison graph is saved under src/web/benchmark_results/result_graphs. Generated artifacts are excluded from version control.

---

## Performance Analysis

Observed speedup is calculated as sequential execution time divided by parallel execution time. Theoretical speedup is computed using Amdahl’s Law assuming a 95 percent parallelizable workload. This allows comparison between practical and theoretical scalability limits.

---

## Ethical Notice

This tool is intended strictly for educational purposes. Only scan systems that you own or have explicit permission to test.

---

## Academic Context

This project demonstrates parallel execution models, performance benchmarking, cancellation semantics, multiprocessing limitations, and practical cybersecurity tooling. The design prioritizes correctness, stability, and reproducibility, making it suitable for academic evaluation and viva discussion.

---

## Final Notes

Generated benchmark results are intentionally ignored via .gitignore. User-level cancellation discards results instead of forcefully terminating worker processes, ensuring system stability while maintaining correct user experience.