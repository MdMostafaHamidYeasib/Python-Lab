"""
#ex1-task1
resources = [[101, "Laptop", "Electronics", 8],
[102, "Projector", "Electronics", 0],
[103, "Whiteboard", "Classroom", 5],
[104, "Microphone", "Audio", 3],
[105, "Camera", "Electronics", 2]
]
def display_resources(resources):
  if len(resources)==0:
    print ("Not available")
    return
  for x in resources:
    print("ID" ,x[0])
    print("Name",x[1])
    print("category",x[2])
    print("Quantity",x[3])
display_resources(resources)  
"""
"""
#exc1-task2
resources = [
[101, "Laptop", "Electronics", 8],
[102, "Projector", "Electronics", 0],
[103, "Whiteboard", "Classroom", 5],
[104, "Microphone", "Audio", 3],
[105, "Camera", "Electronics", 2],
]
def search_by_category(resources, category):
    found=False
    for x in resources:
        if x[2].lower()==category.lower():
            print(x)
            found=True
    if found == False:
            print("Not Found")
search_by_category(resources, "audio") 
"""
#exc1-task3
resources = [
[101, "Laptop", "Electronics", 8],
[102, "Projector", "Electronics", 0],
[103, "Whiteboard", "Classroom", 5],
[104, "Microphone", "Audio", 3],
[105, "Camera", "Electronics", 2],
]
def search_by_category(resources):
    found = False
    for x in  resources:
        if x[3]==0:
            print(x)
            found = True
    if found == False:         
            print("Not Found")
search_by_category(resources)
