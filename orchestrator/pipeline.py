import subprocess

def run_script(script_path):
    print(f"\n--- Running {script_path} ---")
    subprocess.run(["python", script_path], check=True)

if __name__ == "__main__":
    run_script("scraping/scraper.py")
    run_script("processing/cleaner.py")
    run_script("database/integrating.py")
    print("\n✅ Pipeline completed successfully")
