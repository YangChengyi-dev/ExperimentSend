import argparse
import time
import urllib.request
import urllib.parse
import concurrent.futures
import statistics
import sys

# Target file configuration
FILENAME = "邮政通信网络技术.pdf"
# URL encode the filename for the request
ENCODED_FILENAME = urllib.parse.quote(FILENAME)
BASE_URL = "http://localhost:8000"
TARGET_URL = f"{BASE_URL}/{ENCODED_FILENAME}"

def fetch_url(url):
    """
    Fetches the URL and returns (success, duration, bytes_read).
    """
    start_time = time.time()
    try:
        with urllib.request.urlopen(url) as response:
            # Read the entire content to simulate full download
            content = response.read()
            size = len(content)
            status = response.status
            
            if status == 200:
                return True, time.time() - start_time, size
            else:
                return False, time.time() - start_time, 0
    except Exception as e:
        # print(f"Request failed: {e}")
        return False, time.time() - start_time, 0

def run_benchmark(concurrency, total_requests):
    """
    Runs the benchmark with specified concurrency and total requests.
    """
    print(f"==================================================")
    print(f"Benchmark Configuration:")
    print(f"  Target: {TARGET_URL}")
    print(f"  Concurrency: {concurrency}")
    print(f"  Total Requests: {total_requests}")
    print(f"==================================================")
    print("Running...")

    results = []
    start_total = time.time()
    
    # Use ThreadPoolExecutor to simulate concurrent users
    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as executor:
        # Submit all tasks
        futures = [executor.submit(fetch_url, TARGET_URL) for _ in range(total_requests)]
        
        # Collect results as they complete
        for i, future in enumerate(concurrent.futures.as_completed(futures)):
            results.append(future.result())
            if (i + 1) % (total_requests // 10 if total_requests >= 10 else 1) == 0:
                print(f"  Progress: {i + 1}/{total_requests} completed...", end='\r')
    
    end_total = time.time()
    total_duration = end_total - start_total
    print(f"\nBenchmark Completed in {total_duration:.2f} seconds.")
    
    # Analysis
    successes = [r for r in results if r[0]]
    failures = [r for r in results if not r[0]]
    durations = [r[1] for r in successes] # Durations in seconds
    total_bytes = sum([r[2] for r in successes])
    
    print(f"--------------------------------------------------")
    print(f"Metrics:")
    print(f"  Success Rate:       {len(successes)}/{total_requests} ({len(successes)/total_requests*100:.2f}%)")
    
    if successes:
        avg_latency = statistics.mean(durations) * 1000
        median_latency = statistics.median(durations) * 1000
        min_latency = min(durations) * 1000
        max_latency = max(durations) * 1000
        # Calculate P99
        p99_latency = sorted(durations)[int(len(durations) * 0.99)] * 1000 if len(durations) >= 100 else max_latency
        
        throughput_mb_s = (total_bytes / 1024 / 1024) / total_duration
        rps = len(successes) / total_duration
        
        print(f"  Latency (Avg):      {avg_latency:.2f} ms")
        print(f"  Latency (Min):      {min_latency:.2f} ms")
        print(f"  Latency (Max):      {max_latency:.2f} ms")
        print(f"  Latency (P99):      {p99_latency:.2f} ms")
        print(f"  Throughput:         {throughput_mb_s:.2f} MB/s")
        print(f"  Req/Sec (RPS):      {rps:.2f}")
        print(f"  Total Data:         {total_bytes / 1024 / 1024:.2f} MB")
    else:
        print("  No successful requests recorded.")
    print(f"==================================================")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="HTTP Download Benchmark")
    parser.add_argument("--c", type=int, default=10, help="Concurrency level")
    parser.add_argument("--n", type=int, default=10, help="Total number of requests")
    args = parser.parse_args()
    
    # Simple warm-up check
    print("Checking server status...")
    try:
        urllib.request.urlopen(TARGET_URL, timeout=1)
        print("Server is reachable.")
    except Exception as e:
        print(f"Error: Cannot reach server at {TARGET_URL}")
        print(f"Details: {e}")
        print("Please ensure 'http_server.py' is running in a separate terminal.")
        sys.exit(1)

    run_benchmark(args.c, args.n)
