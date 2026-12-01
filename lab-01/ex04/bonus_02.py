import re
s = input("Nhập chuỗi: ")
nums = [int(x) for x in re.findall(r'-?\d+', s)]
print("Giá trị dương:", sum(x for x in nums if x > 0))
print("Giá trị âm:", sum(x for x in nums if x < 0))