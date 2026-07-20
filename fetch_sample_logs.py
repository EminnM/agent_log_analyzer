import json
from datasets import load_dataset

def fetch_sample():
    print("Loading dataset in streaming mode...")
    ds = load_dataset('nebius/swe-agent-trajectories', streaming=True)
    
    print("Fetching first 10 trajectories...")
    sample_trajectories = []
    
    iterator = iter(ds['train'])
    for i in range(10):
        try:
            item = next(iterator)
            # Print the keys of the first item to understand structure
            if i == 0:
                print("Keys of the dataset item:", list(item.keys()))
                for key, val in item.items():
                    print(f"  {key}: type={type(val)}")
            
            # Since some fields might be very large, we can inspect them and keep essential parts
            # e.g., the trajectory list or history
            sample_trajectories.append(item)
            print(f"Fetched trajectory {i+1}")
        except StopIteration:
            print("Dataset has fewer than 10 items.")
            break
            
    # Save the sample to a local JSON file for detailed study and analysis
    output_file = "sample_logs.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(sample_trajectories, f, indent=2, ensure_ascii=False)
    
    print(f"Saved sample trajectories to {output_file}")

if __name__ == "__main__":
    fetch_sample()
