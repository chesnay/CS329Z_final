#!/usr/bin/env python
# coding: utf-8

# In[204]:


# # n = int(input())
# # line = list(map(int, input().split()))
# # line = list(str(input()))


# In[61]:


# 20 10 50
# 9 4 36
def cf(a, b):
    commons = []
    for i in range(1, min(a, b) + 1):
        if a%i == 0 and b%i == 0:
            commons.append(i)
    return commons


# In[72]:


three_areas = list(map(int, input().split()))


# In[73]:


a_x, a_y, a_z = three_areas[0], three_areas[1], three_areas[2]
comp_1 = cf(a_x ,a_y)
comp_2 = cf(a_x, a_z)


# In[75]:


for i in comp_1:
    for j in comp_2:
        if i*j == a_x:
            edge_y = i
            edge_z = j
            break
            
if int(a_z/edge_y) == int(a_y/edge_z):
    edge_x = int(a_z/edge_y)
elif int(a_z/edge_z) == int(a_y/edge_y):
    edge_x = int(a_z/edge_z)
else:
    print('error')


# In[81]:


# print(comp_1, comp_2)
# print(a_x, a_y, a_z)
# print(edge_x, edge_y, edge_z)


# In[78]:


circum = (edge_x + edge_y + edge_z) * 4
print(circum)


# In[ ]: