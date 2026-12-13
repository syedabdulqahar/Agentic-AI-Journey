"""
-> Asynchronous Programming


"""

import asyncio

async def fetch_site(name, delay):
    print(f"{name} se data mangwaya...")
    await asyncio.sleep(delay)           # network wait (simulation)
    print(f"{name} ka data aa gaya")
    return f"{name}: data here"

async def main():
    sites = [
        ("Site A", 3),
        ("Site B", 1),
        ("Site C", 4),
        ("Site D", 2),
    ]
 
    #Sab tasks parallel chalenge
    results = await asyncio.gather(
        *(fetch_site(name, delay) for name, delay in sites)
    ) 
    print("Stored list:", results)
    # Ab sequence mein jod kar print karo
    combined = "\n".join(results)
    print("\n--- Final Output ---")
    print(combined)

asyncio.run(main())