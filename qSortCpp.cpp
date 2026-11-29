#include <iostream>
#include <vector>
#include <fstream>
#include <algorithm>

void quickSort(std::vector<int>& arr, int low, int high) {
    if (low < high) {
        int pivot = arr[high];
        int i = (low - 1);
        for (int j = low; j <= high - 1; j++) {
            if (arr[j] < pivot) {
                i++;
                std::swap(arr[i], arr[j]);
            }
        }
        std::swap(arr[i + 1], arr[high]);
        int pi = i + 1;

        quickSort(arr, low, pi - 1);
        quickSort(arr, pi + 1, high);
    }
}

int main() {
    std::vector<int> data;
    std::ifstream infile("adat.txt");
    
    if (!infile.is_open()) {
        std::cerr << "Hiba: Az adat.txt nem talalhato" << std::endl;
        return 1;
    }

    int number;
    while (infile >> number) {
        data.push_back(number);
    }
    infile.close();

    if (!data.empty()) {
        quickSort(data, 0, data.size() - 1);
    }

    return 0;
}