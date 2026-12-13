import asyncio

async def fetch_data(name, delay):
    print(f"{name}: data mangwa rahe hain...")
    await asyncio.sleep(delay)
    print(f"{name} ko {delay}s lagay")
    # TODO: yahan name ke saath koi data return karo
    

async def main():
    # TODO: fetch_data ko 3 mukhtalif naam aur delays ke saath
    # asyncio.gather() mein chalao
    site=[
        ("google.com",4),
        ("yahoo.com",5),
        ("youtube.com",7)
    ]
    result = await asyncio.gather(
        *(fetch_data(name,delay) for name,delay in site)
    )
    print(result) 

asyncio.run(main())