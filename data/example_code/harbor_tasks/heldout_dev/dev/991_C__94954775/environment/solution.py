candies = int(input())
r = candies
l = 1
while(r > l):
    meio = (r+l)//2
    aux_candies = candies
    cool = 0
    while(aux_candies > 0):
        comeu = min(aux_candies, meio)
        aux_candies -= comeu
        cool += comeu
        aux_candies -= (aux_candies//10)
    if(candies/2 <= cool):
        r = meio
    else:
        l = meio + 1 
print(r)