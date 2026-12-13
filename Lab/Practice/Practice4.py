#Numpy
"""
import numpy as np
arr = np.array([1, 2, 3, 4, 5])
print(arr)
print(type(arr))
"""
"""
import numpy as np
a = np.array(42)
b = np.array([1, 2, 3, 4, 5])
c = np.array([[1, 2, 3], [4, 5, 6]])
d = np.array([[[1, 2, 3], [4, 5, 6]], [[1, 2, 3], [4, 5, 6]]])

print(a.ndim)
print(b.ndim)
print(c.ndim)
print(d.ndim)
"""
"""
import numpy as np

arr = np.array([1, 2, 3, 4], ndmin=5)

print(arr)
print('number of dimensions :', arr.ndim)
"""
"""
import numpy as np
a = np.array(42)
b = np.array([1, 2, 3, 4, 5])
c = np.array([[1, 2, 3], [4, 5, 6]])
d = np.array([[[1, 2, 3], [4, 5, 6]], [[1, 2, 3], [4, 5, 6]]])

print('For a: ', a)
print('For b: ', b[0], b[-2], b[0]+b[-2])
print('For c: ', c[0, 1], c[1, -1])
print('For d: ', d[0, 1, 2])
"""
"""
import numpy as np
arr = np.array([1, 2, 3, 4, 5, 6, 7])

print(arr[1:5])
print(arr[4:])
print(arr[:4])
print(arr[-3:-1])
print(arr[1:5:2])
print(arr[::2])
"""
"""
import numpy as np
arr = np.array([[1, 2, 3, 4, 5], [6, 7, 8, 9, 10]])

print(arr[1, 1:4])
print(arr[0:2, 2])
print(arr[0:2, 1:4])
"""
"""
import numpy as np
arr1 = np.array([1, 2, 3, 4])
arr2 = np.array(['apple', 'banana', 'cherry'])
arr3 = np.array([1, 2, 3, 4], dtype='i4')
arr4 = np.array([1, 2, 3, 4], dtype=float)

print(arr1.dtype)
print(arr2.dtype)
print(arr3.dtype)
print(arr4.dtype)
"""
"""
import numpy as np
arr1 = np.array([1.1, 2.1, 3.1])
arr2 = np.array([1, 0, 3])
newarr1 = arr1.astype(int) # arr.astype('i')
newarr2 = arr2.astype(bool)

print(newarr1)
print(newarr1.dtype)
print(newarr2)
print(newarr2.dtype)
"""
"""
import numpy as np

arr = np.array([1, 2, 3, 4, 5])
x1 = arr.view() # same as: x1 = arr
arr[0] = 32
x2 = arr.copy()
arr[1] = 42

print("original: ", arr)
print("after view: ", x1)
print("original: ", arr)
print("after copy: ", x2)
print("view base: ", x1.base)
print("copy base: ", x2.base)
"""
"""
import numpy as np
arr1 = np.array([[1, 2, 3, 4], [5, 6, 7, 8]])
arr2 = np.array([1, 2, 3, 4], ndmin=5)

print(arr1)
print('shape of array1 :', arr1.shape)
print(arr2)
print('shape of array2 :', arr2.shape)
"""
"""
import numpy as np

arr = np.array([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12])
newarr1 = arr.reshape(4, 3)
newarr2 = arr.reshape(2, 3, 2)

print(newarr1)
print(newarr2)
"""
"""
import numpy as np

arr = np.array([1, 2, 3])

for x in arr:
  print(x)
  """
"""
import numpy as np

arr = np.array([[[1, 2], [3, 4]], [[5, 6], [7, 8]]])

for x in np.nditer(arr):
  print(x)
"""
"""
import numpy as np

arr1 = np.array([1, 2, 3])
arr2 = np.array([1, 2, 3])

newarr1 = np.add(arr1, arr2)
newarr2 = np.sum([arr1, arr2])
newarr3 = np.sum([arr1, arr2], axis=1)
newarr4 = np.sum([arr1, arr2], axis=0)
newarr5 = np.cumsum(arr1)

print(newarr1)
print(newarr2)
print(newarr3)
print(newarr4)
print(newarr5)
"""
"""
import numpy as np

arr1 = np.array([1, 2, 3, 4])
arr2 = np.array([5, 6, 7, 8])

x1 = np.prod(arr1)
x2 = np.prod([arr1, arr2])
newarr1 = np.prod([arr1, arr2], axis=0)
newarr2 = np.prod([arr1, arr2], axis=1)
newarr3 = np.cumprod(arr2)

print(x1)
print(x2)
print(newarr1)
print(newarr2)
print(newarr3)
"""
"""
import numpy as np

arr = np.array([10, 15, 25, 5])

newarr1 = np.diff(arr)
newarr2 = np.diff(arr, n=2)

print(newarr1)
print(newarr2)
"""
"""
import numpy as np

arr1 = np.array([1, 2, 3])
arr2 = np.array([4, 5, 6])

newarr1 = np.concatenate((arr1, arr2))

print(newarr1)
"""
"""
import numpy as np

arr1 = np.array([[1, 2], [3, 4]])
arr2 = np.array([[5, 6], [7, 8]])

# default axis is 0
newarr1 = np.concatenate((arr1, arr2), axis=0)
newarr2 = np.concatenate((arr1, arr2), axis=1)

print(newarr1)
print(newarr2)
"""
"""
import numpy as np

arr1 = np.array([1, 2, 3])
arr2 = np.array([4, 5, 6])

newarr1 = np.stack((arr1, arr2))  # default axis=0
newarr2 = np.stack((arr1, arr2), axis=1)

print(newarr1)
print(newarr2)
"""
"""
import numpy as np

arr1 = np.array([1, 2, 3])
arr2 = np.array([4, 5, 6])

newarr1 = np.stack((arr1, arr2))
newarr2 = np.hstack((arr1, arr2))  
newarr3 = np.vstack((arr1, arr2)) 
newarr4 = np.dstack((arr1, arr2)) 

print(newarr1)
print(newarr2)
print(newarr3)
print(newarr4)
"""
"""
import numpy as np

arr = np.array([1, 2, 3, 4, 5, 6])

newarr1 = np.array_split(arr, 2)
newarr2 = np.array_split(arr, 3)
newarr3 = np.array_split(arr, 4)

print(newarr1)
print(newarr2)
print(newarr3)
print(newarr3[0])
print(newarr3[2])
"""
"""
import numpy as np

arr1 = np.array([[1, 2], [3, 4], [5, 6], [7, 8], [9, 10], [11, 12]])
arr2 = np.array([[1, 2, 3], [4, 5, 6], [7, 8, 9], [10, 11, 12], [13, 14, 15], [16, 17, 18]])

newarr1 = np.array_split(arr1, 3)
newarr2 = np.array_split(arr2, 3)

print(newarr1)
print(newarr2)
"""
"""
import numpy as np

arr2 = np.array([[1, 2, 3], 
						[4, 5, 6], 
						[7, 8, 9], 
						[10, 11, 12], 
						[13, 14, 15], 
						[16, 17, 18]])

newarr1 = np.array_split(arr2, 3)
newarr2 = np.array_split(arr2, 3, 
								 axis=1)

print(newarr1)
print(newarr2)
"""
"""
import numpy as np

arr = np.array([1, 2, 3, 4, 5, 4, 4])

x = np.where(arr == 4)
print("4 value indexes: ", x)

y = np.where(arr%2 == 0)
print("Even value indexes: ", y)
"""
"""
import numpy as np

arr = np.array([1, 3, 5, 7])

x = np.searchsorted(arr, 3)
# side argument can be used if values are equal
y = np.searchsorted(arr, 3, side='right')
z = np.searchsorted(arr, [2, 4, 6])

print(x)
print(y)
print(z)
"""
"""
import numpy as np

arr1 = np.array([3, 2, 0, 1])
arr2 = np.array(['banana', 'cherry', 'apple'])
arr3 = np.array([[3, 2, 4], [5, 0, 1]])

newarr1 = np.sort(arr1)
newarr2 = np.sort(arr2)
newarr3 = np.sort(arr3)

print(arr1)
print(newarr1)
print(newarr2)
print(newarr3)
"""
"""
import numpy as np

arr = np.array([41, 42, 43, 44])

x = [True, False, True, False]

newarr1 = arr[x]
newarr2 = arr[ [True, False, True, False] ]

print(arr)
print(newarr1)
print(newarr2)
"""
"""
import numpy as np

arr = np.array([41, 42, 43, 44])

filter_arr = arr > 42

newarr1 = arr[filter_arr]
newarr2 = arr[arr > 42]
newarr3 = arr[arr%2 == 0]

print(filter_arr)
print(newarr1)
print(newarr2)
print(newarr3)
"""
"""
from numpy import random

ri1 = random.randint(100)
ri2 = random.randint(100, size=(5))
ri3 = random.randint(100, size=(3, 5))

print(ri1)
print(ri2)
print(ri3)
"""
"""
from numpy import random

rf1 = random.rand()
rf2 = random.rand(5)
rf3 = random.rand(3, 5)

print(rf1)
print(rf2)
print(rf3)
"""
"""
from numpy import random

rc1 = random.choice([3, 5, 7, 9])
rc2 = random.choice([3, 5, 7, 9], size=(5))
rc3 = random.choice([3, 5, 7, 9], size=(3, 5))

print(rc1)
print(rc2)
print(rc3)
"""
"""
from numpy import random
import numpy as np

arr1 = np.array([1, 2, 3, 4, 5])
arr2 = np.array([1, 2, 3, 4, 5])

random.shuffle(arr1)
newarr1 = random.permutation(arr2)

print(arr1)
print(arr2)
print(newarr1)
"""
"""
import numpy as np

def myadd(x, y):
  return x+y

my_new_add = np.frompyfunc(myadd, 2, 1)

print(my_new_add([1, 2, 3, 4], [5, 6, 7, 8]))
"""
"""
import numpy as np

def myadd(x, y):
  return x+y

my_new_add = np.frompyfunc(myadd, 2, 1)

print(my_new_add([1, 2, 3, 4], [5, 6, 7, 8]))
"""
"""
#Pandas
import pandas as pd

a = [10, 70, 20] # list
b = (10, 70, 20) # tuple

myvar1 = pd.Series(a)
myvar2 = pd.Series(b, index = ["x", "y", "z"])

print(myvar1)
print(myvar1[0], myvar1[2]) # cannot use negative index
print(myvar2)
print(myvar2["x"], myvar2["z"])
"""
"""
import pandas as pd

# dictionary
calories = {"day1": 420, "day2": 380, "day3": 390}

myvar3 = pd.Series(calories)
myvar4 = pd.Series(calories, index = ["day1", "day2"])

print(myvar3)
print(myvar3["day1"], myvar3["day3"])
print(myvar4)
print(myvar3["day1"], myvar3["day2"])
"""
"""
import pandas as pd

data = {
  "calories": [420, 380, 390],
  "duration": [50, 40, 45]
}

# create a DataFrame object from dictionary
df = pd.DataFrame(data)

print(df)
"""
"""
import pandas as pd

data = {
  "calories": [420, 380, 390],
  "duration": [50, 40, 45]
}

#load data into a DataFrame object:
df = pd.DataFrame(data)

print(df)
#use a row index
print(df.loc[0])
#use a list of indexes
print(df.loc[[0, 2]])
"""
"""
import pandas as pd

data = {
  "calories": [420, 380, 390],
  "duration": [50, 40, 45]
}

df = pd.DataFrame(data, index = ["day1", "day2", "day3"])

print(df)
#use a named index
print(df.loc["day2"])
#use a list of named indexes
print(df.loc[["day2", "day1"]])
"""
"""
#Matplotlib
import matplotlib.pyplot as plt
import numpy as np

xpoints = np.array([0, 6])
ypoints = np.array([0, 250])

plt.plot(xpoints, ypoints)
plt.show()
"""
"""
import matplotlib.pyplot as plt
import numpy as np

xpoints = np.array([1, 2, 6, 8])
ypoints = np.array([3, 8, 1, 10])

plt.plot(xpoints, ypoints)
plt.show()
"""
"""
import matplotlib.pyplot as plt
import numpy as np

ypoints = np.array([3, 8, 1, 10, 5, 7])

plt.plot(ypoints)
plt.show()
"""
"""
import matplotlib.pyplot as plt
import numpy as np

ypoints = np.array([3, 8, 1, 10])

plt.plot(ypoints, 's--r')
plt.show()
"""
"""
import matplotlib.pyplot as plt
import numpy as np

ypoints = np.array([3, 8, 1, 10])

plt.plot(ypoints, marker = 'o', ms = 20, mec = 'r', mfc = 'b')

plt.show()
"""
"""
import matplotlib.pyplot as plt
import numpy as np

ypoints = np.array([3, 8, 1, 10])

plt.plot(ypoints, linestyle = 'dashed', color = 'r', linewidth = '5')
plt.show()
"""
"""
import matplotlib.pyplot as plt
import numpy as np

x1 = np.array([0, 1, 2, 3])
y1 = np.array([3, 8, 1, 10])
x2 = np.array([0, 1, 2, 3])
y2 = np.array([6, 2, 7, 11])

plt.plot(x1, y1)
plt.plot(x2, y2)
# alternative of previous two lines
# plt.plot(x1, y1, x2, y2)

plt.show()
"""
"""
import numpy as np
import matplotlib.pyplot as plt

x = np.array([80, 90, 100, 110, 120])
y = np.array([240, 260, 280, 300, 320])

font1 = {'family':'serif','color':'blue','size':20}
font2 = {'family':'serif','color':'darkred','size':15}

plt.title("Sports Watch Data", loc='center', fontdict = font1)
plt.xlabel("Average Pulse", fontdict = font2)
plt.ylabel("Calorie Burnage", fontdict = font2)

plt.plot(x, y)
plt.show()
"""

import matplotlib.pyplot as plt
import numpy as np

#plot 1:
x = np.array([0, 1, 2, 3])
y = np.array([3, 8, 1, 10])
#the figure has 1 row, 2 columns, and this plot is the first plot.
plt.subplot(1, 2, 1)
plt.plot(x,y)
plt.title("SALES")

#plot 2:
x = np.array([0, 1, 2, 3])
y = np.array([10, 20, 30, 40])
plt.subplot(1, 2, 2)
plt.plot(x,y)
plt.title("INCOME")

plt.suptitle("MY SHOP")
plt.show()