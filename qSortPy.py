import sys

sys.setrecursionlimit(250000)

def quick_sort(arr, low, high):
    if low < high:
        pivot = arr[high]
        i = low - 1
        for j in range(low, high):
            if arr[j] < pivot:
                i += 1
                arr[i], arr[j] = arr[j], arr[i]
        arr[i + 1], arr[high] = arr[high], arr[i + 1]
        pi = i + 1

        quick_sort(arr, low, pi - 1)
        quick_sort(arr, pi + 1, high)

def main():
    try:
        with open("adat.txt", "r") as f:
            data = [int(line.strip()) for line in f]
    except FileNotFoundError:
        print("Hiba: Az adat.txt nem talalhato")
        return

    if data:
        quick_sort(data, 0, len(data) - 1)

if __name__ == "__main__":
    main()