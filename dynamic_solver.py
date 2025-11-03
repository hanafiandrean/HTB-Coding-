from pwn import remote, context
import re, sys

context.log_level = "info"  
def min_path_sum(flat, n, m):
    INF = 10**18
    dp = [INF]*m
    it = iter(flat)
    for i in range(n):
        for j in range(m):
            v = next(it)
            if i == 0 and j == 0:
                dp[j] = v
            elif i == 0:
                dp[j] = dp[j-1] + v
            elif j == 0:
                dp[j] = dp[j] + v
            else:
                dp[j] = min(dp[j], dp[j-1]) + v
    return dp[-1]

def recv_until_test(io, t):
    io.recvuntil(f"Test {t}/100\n".encode())

def read_dims(io):
    #baris berikutnya harus "i j"
    line = io.recvline().decode(errors="ignore").strip()
    i, j = map(int, line.split())
    return i, j

def read_grid_numbers(io, need):
    nums = []
    while len(nums) < need:
        line = io.recvline().decode(errors="ignore")
        nums.extend(map(int, re.findall(r"-?\d+", line)))
    return nums[:need]

def main():
    host, port = "83.136.251.67", 55578
    if len(sys.argv) == 2 and ":" in sys.argv[1]:
        host, port = sys.argv[1].split(":"); port = int(port)

    io = remote(host, port)

    recv_until_test(io, 1)

    for t in range(1, 101):
        i, j = read_dims(io)
        need = i * j
        flat = read_grid_numbers(io, need)
        #hitung & kirim jawaban
        ans = min_path_sum(flat, i, j)
        io.sendline(str(ans).encode())

        if t < 100:
            recv_until_test(io, t+1)

    #get-flag
    data = io.recvall(timeout=3)
    m = re.search(rb'HTB\{[^}]+\}', data or b'')
    if m:
        print(m.group(0).decode())
    else:
        print((data or b'').decode(errors="ignore"))

if __name__ == "__main__":
    main()
