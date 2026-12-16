from pathlib import Path
import json

abc = Path("AAPL.json") 

print(type(abc))
print(abc)

if abc.exists():
    with open(abc, "r", encoding="utf-8") as f:
        returned = json.load(f)

print(type(returned))
print(returned.keys())