import asyncio
async def make_tea():
  print("Started Making Tea")
  await asyncio.sleep(2)
  print("Tea is ready")
async def make_toast():
  print("Started Making Toast")
  await asyncio.sleep(1)
  print("Toast is ready")
async def main():
  await asyncio.gather(make_tea(),make_toast())
asyncio.run(main())