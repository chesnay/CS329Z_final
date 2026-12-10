# 136A - Presents
# https://codeforces.com/problemset/problem/136/A

# Input:
# 1) Número de amigos
# 2) Número del amigo P que recibió el amigo I
amigos = int(input())
num_amigos = list(map(int, input().split()))

# ¿De qué amigo recibió regalo el amigo I?
# I = Índice el arreglo de amigos P
recibio_de = []

# Recorre la lista de números de amigo P 
for amigo_actual in range(0,amigos):

    # ¿El amigo I le dio a qué amigo P?
    dio_a = num_amigos[amigo_actual]

    # ¿En la lista de amigos, quién está en la posición del amigo P?
    pos_amigos = num_amigos[dio_a-1]

    # ¿De quién recibió regalo el amigo I?
    recibio_de.insert(pos_amigos-1, str(dio_a))

# Imprime el arreglo con el número del amigo que le dio regalo al amigo I
print(' '.join(recibio_de))