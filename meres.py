import subprocess
import time
import csv
import os

LANGUAGES = {
    "C++": "./qSortCpp", # 'docker run --rm --network none --cpuset-cpus="2" -v "$PWD":/app -w /app ubuntu:24.04 ./qSortCpp',
    "Java": "java qSortJava", # 'docker run --rm --network none --cpuset-cpus="2" -v "$PWD":/app -w /app openjdk:latest java qSortJava',
    "Python": "python3 qSortPy.py" #'docker run --rm --network none --cpuset-cpus="2" -v "$PWD":/app -w /app python:3-slim python3 qSortPy.py'
}

ITERATIONS = 100
OUTPUT_FILE = "meres_eredmenyek.csv"

def discover_amd_energy_path():
    base_path = "/sys/class/powercap"
    if not os.path.exists(base_path):
        return None
    
    for folder in os.listdir(base_path):
        if "rapl" in folder:
            name_file = os.path.join(base_path, folder, "name")
            energy_file = os.path.join(base_path, folder, "energy_uj")
            
            if os.path.exists(name_file) and os.path.exists(energy_file):
                with open(name_file, "r") as f:
                    content = f.read().lower()
                    if "package" in content or "amd" in content:
                        return energy_file
    return None

ENERGY_PATH = discover_amd_energy_path()

def read_energy_joules():
    with open(ENERGY_PATH, "r") as f:
        microjoules = int(f.read())
    return microjoules / 1000000.0

def baseline(duration=5):
    e_start = read_energy_joules()
    time.sleep(duration)
    e_end = read_energy_joules()
    return (e_end - e_start) / duration

#GMI által generált tartalom
def run_benchmark():
    if not ENERGY_PATH:
        print("Nem talalhato az AMD Energy / Powercap")
        return

    print(f"energia fogyasztas: {ENERGY_PATH}")
    
    idle_watts = baseline(5)
    print(f"alapfogyasztas: {idle_watts:.2f} W")

    file_exists = os.path.isfile(OUTPUT_FILE)
    with open(OUTPUT_FILE, "a", newline="") as csvfile:
        writer = csv.writer(csvfile)
        if not file_exists:
            writer.writerow(["Language", "Iteration", "Execution_Time_sec", "Net_Energy_Joule", "EDP"])

        for lang, cmd in LANGUAGES.items():
            print(f"\n{lang} meres")
            # Warm-up
            print(f"[{lang}] Warm-up")
            subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(2)

            for i in range(1, ITERATIONS + 1):
                e_start = read_energy_joules()
                t_start = time.perf_counter()
                
                subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                
                t_end = time.perf_counter()
                e_end = read_energy_joules()
                
                exec_time = t_end - t_start
                gross_energy = e_end - e_start
                
                net_energy = gross_energy - (idle_watts * exec_time)
                if net_energy < 0: net_energy = 0.0
                
                edp = net_energy * exec_time
                
                writer.writerow([lang, i, f"{exec_time:.6f}", f"{net_energy:.4f}", f"{edp:.6f}"])
                print(f"[{lang}] {i:02d}/{ITERATIONS}. kör - Idő: {exec_time:.4f}s | Tiszta Energia: {net_energy:.4f}J")
                
                time.sleep(1)
            #GMI által generált tartalom VÉGE

    print(f"\n output: '{OUTPUT_FILE}'")

if __name__ == "__main__":
    if os.geteuid() != 0:
        print("sudo jogosultsag kell")
    else:
        run_benchmark()