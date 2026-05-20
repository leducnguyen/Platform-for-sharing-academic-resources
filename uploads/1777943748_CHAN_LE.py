n = int(input())
for i in range(n):
    s = input()
    ok = True
    count = 0
    for j in range(len(s)-1):
        count += int(s[j])
        if int(s[j]) != int(s[j+1])+2 and int(s[j]) != int(s[j+1])-2:
            ok = False
            break
    count += int(s[len(s)-1])
    if ok == True and count % 10 == 0:
        print("YES")
    else:
        print("NO")
