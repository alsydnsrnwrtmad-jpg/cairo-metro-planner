from station import * 
class Merge_sort:
# used for sorting the stations in alphabetical order
# time complexity is O(n log n) and space complexity is O(n) for the auxiliary array (aux) in code
    def merge(self, a, aux, lo, mid, hi):

        for k in range(lo, hi + 1):
            aux[k] = a[k]

        i = lo
        j = mid + 1

        for k in range(lo, hi + 1):

            if i > mid:
                a[k] = aux[j]
                j += 1

            elif j > hi:
                a[k] = aux[i]
                i += 1

            elif aux[i].lower() <= aux[j].lower():
                a[k] = aux[i]
                i += 1

            else:
                a[k] = aux[j]
                j += 1


    def sort(self, a, aux, lo, hi):

        if hi <= lo:
            return

        mid = lo + (hi - lo) // 2

        self.sort(a, aux, lo, mid)
        self.sort(a, aux, mid + 1, hi)

        self.merge(a, aux, lo, mid, hi)


    def merge_algo(self, a):

        aux = [None] * len(a)

        self.sort(a, aux, 0, len(a) - 1)

        return a
merge_sort=Merge_sort()
result = merge_sort.merge_algo(stations_list)


