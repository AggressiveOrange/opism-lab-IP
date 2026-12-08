<!--
Бланк звіту до лабораторної роботи «Мережевий рівень».
Скопіювати цей файл у власний публічний репозиторій звіту як README.md і заповнити.
Вивід команд вставляти текстом у блоки коду, а не знімками екрана.
Порожні поля не допускаються: якщо щось не вдалося, записати, що саме і чому.
-->

# Лабораторна робота 4. Мережевий рівень

| Поле | Значення |
|---|---|
| ПІБ | Савчук Костянтин Андрійович |
| Група | ІПЗ-2.01 |
| Ідентифікатор | se-201-28 |
| Дата виконання | 00.12.24 |
| Середовище | GitHub Codespaces |

## Параметри варіанта

<!-- Переписати з картки stand/cards/<id>.md. -->

| Параметр | Значення |
|---|---|
| `srv` | 203.0.113.79 |
| `vpn` | 192.168.8.93 |
| Корпоративна мережа | 172.22.0.0/16 |
| `intra` | 172.22.132.83 |
| Службова адреса стенда | 192.168.8.126 |
| T1 … T6 | T1 `203.0.113.86`, T2 `192.0.2.9`, T3 `203.0.113.102`, T4 `203.0.113.62`, T5 `203.0.113.201`, T6 `203.0.113.115` |

<!-- Якщо стенд перезапускався під час роботи, вказати, після якого завдання. -->

## Завдання 1. Власна адреса і таблиця маршрутів

Вивід кроків 1.1, 1.3 і 1.4:

```text
lo               UNKNOWN        127.0.0.1/8 
eth0@if13        UP             192.168.8.54/25 
default via 192.168.8.1 dev eth0 
192.168.8.0/25 dev eth0 proto kernel scope link src 192.168.8.54

192.168.8.93 dev eth0 src 192.168.8.54 uid 0 
    cache 
203.0.113.79 via 192.168.8.1 dev eth0 src 192.168.8.54 uid 0 
    cache 
172.22.132.83 via 192.168.8.1 dev eth0 src 192.168.8.54 uid 0 
    cache 
PING 192.168.8.93 (192.168.8.93) 56(84) bytes of data.
64 bytes from 192.168.8.93: icmp_seq=1 ttl=64 time=0.075 ms
64 bytes from 192.168.8.93: icmp_seq=2 ttl=64 time=0.061 ms

--- 192.168.8.93 ping statistics ---
2 packets transmitted, 2 received, 0% packet loss, time 1062ms
rtt min/avg/max/mdev = 0.061/0.068/0.075/0.007 ms
PING 203.0.113.79 (203.0.113.79) 56(84) bytes of data.
64 bytes from 203.0.113.79: icmp_seq=1 ttl=62 time=0.125 ms
64 bytes from 203.0.113.79: icmp_seq=2 ttl=62 time=0.089 ms

--- 203.0.113.79 ping statistics ---
2 packets transmitted, 2 received, 0% packet loss, time 1022ms
rtt min/avg/max/mdev = 0.089/0.107/0.125/0.018 ms

lo               UNKNOWN        127.0.0.1/8 
lan0@if14        UP             192.168.8.1/25 
wan0@if15        UP             100.81.231.202/29 
default via 100.81.231.201 dev wan0 
100.81.231.200/29 dev wan0 proto kernel scope link src 100.81.231.202 
192.168.8.0/25 dev lan0 proto kernel scope link src 192.168.8.1 
lo               UNKNOWN        127.0.0.1/8 
dc0@if18         UP             203.0.113.1/24 
cust0@if19       UP             100.81.231.201/29 
100.81.231.200/29 dev cust0 proto kernel scope link src 100.81.231.201 
192.0.2.0/24 via 203.0.113.79 dev dc0 
203.0.113.0/24 dev dc0 proto kernel scope link src 203.0.113.1
```

Розрахунок для власної адреси (крок 1.2), хід розрахунку:

| Показник | Значення |
|---|---|
| Адреса і префікс `pc` | 192.168.8.54/25 |
| Маска | 255.255.255.128/25 |
| Адреса мережі | 192.168.8.0/25 |
| Широкомовна адреса | 192.168.8.127 |
| Кількість адрес вузлів | 126 |
| Чи належить мережі адреса `vpn` | Так (192.168.8.93 входить до 192.168.8.0/25) |
| Чи належить мережі службова адреса | Так (192.168.8.126 входить до 192.168.8.0/25) |
| Шлюз за замовчуванням | 192.168.8.1 |

| Адреса | Маршрут, обраний ядром | Наступний вузол | TTL у відповіді `ping` |
|---|---|---|---|
| `vpn` | 192.168.8.93 dev eth0 src 192.168.8.54 uid 0 | 192.168.8.0/25 | 64 |
| `srv` | 203.0.113.79 via 192.168.8.1 dev eth0 src 192.168.8.54 uid 0 | 192.168.8.1 | 62 |
| `intra` | | 192.168.8.1 | — |

| Маршрутизатор | Інтерфейс | Адреса і префікс | Мережа |
|---|---|---|---|
| home | lan0 | 192.168.8.1/25 | 192.168.8.0/25 |
| home | wan0 | 100.81.231.202/29 | 100.81.231.200/29 |
| isp | dc0 | 203.0.113.1/24 | 203.0.113.0/24 |
| isp | cust0 | 100.81.231.201/29 | 100.81.231.200/29 |

1. Чому для адреси `vpn` у виводі `ip route get` немає слова `via`, а для `srv` є?<br>
Комп'ютер має адресу з префіксом 192.168.8.54/25. Префікс /25 охоплює діапазон адрес від 192.168.8.0 до 192.168.8.127. Адреса vpn 192.168.8.93 потрапляє в цей діапазон, тому для неї комп'ютер надсилає пакети на пряму через інтерфейс eth0. Адреса srv 203.0.113.7 це чужа адреса, яку комп'ютер не бачить у своїй локальній мережі, тому віддає пакет маршрутизотору-посереднику via 192.168.8.1

2. Відповідь від `vpn` прийшла з TTL 64, від `srv` — з меншим. Скільки маршрутизаторів на шляху відповіді від `srv`? Покажіть розрахунок.<br>
На початку запас TTL для пакета становить 64. Кожен маршрутизатор на шляху зменшує його на 1 щоб пакет не зациклився в мережі. У виводі ping до srv було отримано TTL 62, звідси 64 - 62 = 2. На шляху відповіді srv було 2 маршрутизатора.

3. Скільки адрес вашої мережі залишаються вільними для нових вузлів? Які зайняті адреси ви врахували?<br>
Маска /25 означає, що з 32 бітів IPv4-адреси 25 бітів фіксовані, а на номери вузлів залишається 32 - 25 = 7 біт. 2^7 = 128 комбінацій. Враховані адреси: 192.168.8.0 (адреса мережі), 192.168.8.127 (широкомовна адреса), 192.168.8.1 (home), 192.168.8.54 (pc), 192.168.8.93 (vpn). 128 - 5 = 123 вільні адреси.

## Завдання 2. Шлях пакета

Вивід кроків 2.1 і 2.2:

```text
ping: invalid argument: '203.0.113.79'
ping: invalid argument: '203.0.113.79'
ping: invalid argument: '203.0.113.79'

From 192.168.8.1 icmp_seq=1 Time to live exceeded
From 100.81.231.201 icmp_seq=1 Time to live exceeded
64 bytes from 203.0.113.79: icmp_seq=1 ttl=62 time=0.086 ms
```

| Крок | Адреса з трасування | Маршрутизатор або вузол | Інтерфейс (`lan0`, `wan0`, …) |
|---|---|---|---|
| 1 | 192.168.8.1 | home | lan0 |
| 2 | 100.81.231.201 | isp | cust0 |
| 3 | 203.0.113.79 | srv | srv |

1. Чому на кроці 2 трасування показано адресу `isp` у каналі з `home`, а не його адресу в мережі сервера?<br>
На 2 кроці пакет дійшов до isp і там вичерпав свій TTL. isp відправив відповідь назад у бік home. Адреса 203.0.113.1 належить іншому інтерфейсу isp, тому вона не висвічується.

2. Пакет із TTL 3 отримав відповідь від самого сервера, а не повідомлення Time Exceeded. Чому?<br>
Пакет дійшов до srv із значенням TTL 0, але оскільки srv це не проміжний вузол а кінцевий, то сервер отримує пакет і віддає відповідь.

3. Маршрутизатор `vpn` перебуває у вашій мережі. Чому його немає в трасуванні до `srv`?<br>
Пакети до srv через vpn не проходять, тому його немає в трасуванні. vpn використовується у корпоративній мережі.

## Завдання 3. Статичний маршрут і перетин підмереж

Вивід кроків 3.1 і 3.2:

```text
PING 172.22.132.83 (172.22.132.83) 56(84) bytes of data.
From 100.81.231.201 icmp_seq=1 Destination Net Unreachable
From 100.81.231.201 icmp_seq=2 Destination Net Unreachable

--- 172.22.132.83 ping statistics ---
2 packets transmitted, 0 received, +2 errors, 100% packet loss, time 1039ms

traceroute to 172.22.132.83 (172.22.132.83), 4 hops max, 60 byte packets
 1  192.168.8.1  0.043 ms  0.015 ms  0.016 ms
 2  * * *
 3  * * *
 4  * * *

default via 192.168.8.1 dev eth0 
172.22.0.0/16 via 192.168.8.93 dev eth0 
192.168.8.0/25 dev eth0 proto kernel scope link src 192.168.8.54 
172.22.132.83 via 192.168.8.93 dev eth0 src 192.168.8.54 uid 0 
    cache 
PING 172.22.132.83 (172.22.132.83) 56(84) bytes of data.
64 bytes from 172.22.132.83: icmp_seq=1 ttl=63 time=0.123 ms
64 bytes from 172.22.132.83: icmp_seq=2 ttl=63 time=0.070 ms

--- 172.22.132.83 ping statistics ---
2 packets transmitted, 2 received, 0% packet loss, time 1060ms
rtt min/avg/max/mdev = 0.070/0.096/0.123/0.026 ms
traceroute to 172.22.132.83 (172.22.132.83), 30 hops max, 60 byte packets
 1  192.168.8.93  0.052 ms  0.016 ms  0.015 ms
 2  172.22.132.83  0.037 ms  0.026 ms  0.042 ms
intra 172.22.132.83
```

Вивід кроку 3.3:

```text
default via 192.168.8.1 dev eth0 
172.22.0.0/16 via 192.168.8.93 dev eth0 
192.168.8.0/25 dev eth0 proto kernel scope link src 192.168.8.54 
203.0.113.0/24 dev ov0 proto kernel scope link src 203.0.113.200 
203.0.113.79 dev ov0 src 203.0.113.200 uid 0 
    cache 
PING 203.0.113.79 (203.0.113.79) 56(84) bytes of data.
From 203.0.113.200 icmp_seq=1 Destination Host Unreachable
From 203.0.113.200 icmp_seq=2 Destination Host Unreachable
From 203.0.113.200 icmp_seq=3 Destination Host Unreachable

--- 203.0.113.79 ping statistics ---
3 packets transmitted, 0 received, +3 errors, 100% packet loss, time 2081ms
pipe 3
64 bytes from 172.22.132.83: icmp_seq=1 ttl=63 time=0.072 ms
curl: (7) Failed to connect to 203.0.113.79 port 80 after 3062 ms: Couldn't connect to server
64 bytes from 203.0.113.79: icmp_seq=1 ttl=62 time=0.084 ms
```

| Показник | До маршруту (3.1) | Після маршруту (3.2) | З інтерфейсом `ov0` (3.3) |
|---|---|---|---|
| Маршрут до `intra` за `ip route get` | 172.22.132.83 via 192.168.8.1 dev eth0 src 192.168.8.54 uid 0 | 172.22.132.83 via 192.168.8.93 dev eth0 src 192.168.8.54 uid 0 | — |
| Результат `ping` до `intra` | 2 packets transmitted, 0 received, 100% packet loss | 2 packets transmitted, 2 received, 0% packet loss | 64 bytes from 172.22.132.83: icmp_seq=1 ttl=63 |
| Хто надіслав повідомлення ICMP (якщо було) | From 100.81.231.201 icmp_seq=1 Destination Net Unreachable | — | From 203.0.113.200 icmp_seq=1 Destination Host Unreachable |
| Маршрут до `srv` за `ip route get` | — | — | 203.0.113.79 dev ov0 src 203.0.113.200 uid 0 |
| Результат `ping` до `srv` | — | — | 3 packets transmitted, 0 received, 100% packet loss |

Команда додавання маршруту (як виконано):

Адреса, призначена `ov0`, і чому її обрано:

1. Хто надіслав повідомлення Destination Net Unreachable у кроці 3.1? Поясніть за таблицями маршрутів кроку 1.4, чому саме цей вузол.

2. Чому після додавання маршруту трасування до `intra` має два кроки, а TTL відповіді — 63?

3. У кроці 3.3 повідомлення Destination Host Unreachable надійшло з адреси, що належить вашому вузлу. Чому?

4. Чому `srv` став недоступним, а `intra` і решта адрес — ні?

5. Запропонуйте, як повернути доступ до `srv`, не видаляючи `ov0` і не змінюючи його адресу. Яке правило вибору маршруту ви використали?

## Завдання 4. Трансляція адрес

Вивід кроків 4.1 і 4.2:

```text
client 100.81.231.202:46154
server 203.0.113.79:80
local 192.168.8.54:46154
tcp      6 119 TIME_WAIT src=192.168.8.54 dst=203.0.113.79 sport=46154 dport=80 src=203.0.113.79 dst=100.81.231.202 sport=80 dport=46154 [ASSURED] mark=0 use=1

-P PREROUTING ACCEPT
-P INPUT ACCEPT
-P OUTPUT ACCEPT
-P POSTROUTING ACCEPT
-A PREROUTING -i wan0 -p tcp -m tcp --dport 6020 -j DNAT --to-destination 192.168.8.54:6020
-A POSTROUTING -o wan0 -j MASQUERADE
```

Вивід кроку 4.3:

```text
[1] 158
[2] 161
[3] 162
connect 100.81.231.202:6020: connected

connect 100.81.231.202:6021: refused

[2]-  Done                    timeout 6 nc -l $P > /lab/work/t4_3_nc1.txt
[1]-  Exit 124                timeout 8 tcpdump -ni eth0 "tcp[tcpflags] & tcp-syn != 0 and (port $P or port $((P+1)))" > /lab/work/t4_3_t4.txt 2> /dev/null
[3]+  Exit 124                timeout 6 nc -l $((P+1)) > /lab/work/t4_3_nc2.txt
nc1: srv 7d27e51d
nc2: 
20:47:19.019038 IP 203.0.113.79.48630 > 192.168.8.54.6020: Flags [S], seq 3450200734, win 64240, options [mss 1460,sackOK,TS val 1583281448 ecr 0,nop,wscale 7], length 0
20:47:19.019048 IP 192.168.8.54.6020 > 203.0.113.79.48630: Flags [S.], seq 658986857, ack 3450200735, win 65160, options [mss 1460,sackOK,TS val 2974686648 ecr 1583281448,nop,wscale 7], length 0
```

| Показник | Значення |
|---|---|
| Адреса і порт клієнта за `curl` (локально) | 192.168.8.54:46154 |
| Адреса і порт клієнта за `srv` | 100.81.231.202:46154 |
| Що змінено при трансляції | адресу відправника змінено з 192.168.8.54 на 100.81.231.202 |
| Переадресований порт `P` | 6020 |
| Результат `/connect` на порт `P` | nc: missing port number, curl повернув port: 1024-65535 |
| Рядок, отриманий `nc` на порту `P` | nc1: |
| Результат `/connect` на порт `P + 1` | curl повернув port: 1024-65535 |

Запис таблиці трансляцій з кроку 4.1:

| Четвірка | Адреса відправника | Порт відправника | Адреса одержувача | Порт одержувача |
|---|---|---|---|---|
| Перша | 192.168.8.54 | 46154 | 203.0.113.79 | 80 |
| Друга | 203.0.113.79 | 80 | 100.81.231.202 | 46154 |

1. Поясніть, що описує кожна з двох четвірок запису і як `home` використовує другу.

2. Сервер з'єднувався з адресою `home`, а в дампі кроку 4.3 сегмент SYN адресовано вашому вузлу. Де і за яким правилом змінено адресу одержувача?

3. Чому з'єднання на порт `P + 1` відхилено, хоча на `pc` цей порт прослуховувався? Який вузол відповів відмовою?

4. Зовнішня адреса `home` належить діапазону 100.64.0.0/10. Що це означає для абонента з такою адресою в реальній мережі?

## Завдання 5. Діагностика за повідомленнями ICMP

Вивід кроку 5.1 (дозволено скоротити повтори однакових рядків `ping`, позначивши пропуск `…`):

```text
=== 203.0.113.86
--- 203.0.113.86 ping statistics ---
3 packets transmitted, 0 received, 100% packet loss, time 2063ms
code=200 total=0.000829
 1  192.168.8.1  0.059 ms
 2  100.81.231.201  0.040 ms
 3  203.0.113.86  0.048 ms
=== 192.0.2.9
From 100.81.231.201 icmp_seq=1 Time to live exceeded
From 100.81.231.201 icmp_seq=2 Time to live exceeded
From 100.81.231.201 icmp_seq=3 Time to live exceeded
--- 192.0.2.9 ping statistics ---
3 packets transmitted, 0 received, +3 errors, 100% packet loss, time 2087ms
curl: (7) Failed to connect to 192.0.2.9 port 80 after 0 ms: Couldn't connect to server
code=000 total=0.000389
 1  192.168.8.1  0.041 ms
 2  100.81.231.201  0.038 ms
 3  203.0.113.79  0.042 ms
 4  100.81.231.201  0.034 ms
 5  203.0.113.79  0.040 ms
 6  100.81.231.201  0.042 ms
=== 203.0.113.102
64 bytes from 203.0.113.102: icmp_seq=1 ttl=62 time=0.088 ms
64 bytes from 203.0.113.102: icmp_seq=2 ttl=62 time=0.075 ms
64 bytes from 203.0.113.102: icmp_seq=3 ttl=62 time=0.077 ms
--- 203.0.113.102 ping statistics ---
3 packets transmitted, 3 received, 0% packet loss, time 2033ms
code=200 total=0.000733
 1  192.168.8.1  0.034 ms
 2  100.81.231.201  0.046 ms
 3  203.0.113.102  0.028 ms
=== 203.0.113.62
From 100.81.231.201 icmp_seq=1 Packet filtered
From 100.81.231.201 icmp_seq=2 Packet filtered
From 100.81.231.201 icmp_seq=3 Packet filtered
--- 203.0.113.62 ping statistics ---
3 packets transmitted, 0 received, +3 errors, 100% packet loss, time 2032ms
curl: (7) Failed to connect to 203.0.113.62 port 80 after 0 ms: Couldn't connect to server
code=000 total=0.000130
 1  192.168.8.1  0.051 ms
 2  100.81.231.201  0.040 ms
 3  100.81.231.201  0.027 ms !X
=== 203.0.113.201
--- 203.0.113.201 ping statistics ---
3 packets transmitted, 0 received, 100% packet loss, time 2034ms
curl: (28) Failed to connect to 203.0.113.201 port 80 after 5002 ms: Timeout was reached
code=000 total=5.002202
 1  192.168.8.1  0.070 ms
 2  100.81.231.201  0.045 ms
 3  *
 4  *
 5  *
 6  *
=== 203.0.113.115
From 100.81.231.201 icmp_seq=1 Destination Host Unreachable
From 100.81.231.201 icmp_seq=2 Destination Host Unreachable
From 100.81.231.201 icmp_seq=3 Destination Host Unreachable
--- 203.0.113.115 ping statistics ---
3 packets transmitted, 0 received, +3 errors, 100% packet loss, time 2078ms
pipe 3
curl: (7) Failed to connect to 203.0.113.115 port 80 after 3065 ms: Couldn't connect to server
code=000 total=3.065640
 1  192.168.8.1  0.048 ms
 2  100.81.231.201  0.036 ms
 3  *
 4  *
 5  *
 6  *
```

| Адреса | Результат `ping` | Помилка `curl` і `total` | Останній крок `traceroute` | Хто надіслав ICMP | Спосіб поведінки |
|---|---|---|---|---|---|
| T1 | 3 packets transmitted, 0 received, 100% packet loss | code=200 total=0.000829 | 3  203.0.113.86  0.048 ms | — | вузол працює, але не відповідає на ping |
| T2 | 3 packets transmitted, 0 received, 100% packet loss | curl: (7) Failed to connect to 192.0.2.9 port 80 after 0 ms: Couldn't connect to server, code=000 total=0.000389 | 6  100.81.231.201  0.042 ms | 100.81.231.201 (isp) | пакети потрапляють у петлю маршрутизації |
| T3 | 3 packets transmitted, 3 received, 0% packet loss | code=200 total=0.000733 | 3  203.0.113.102  0.028 ms | — | вузол працює |
| T4 | 3 packets transmitted, 0 received, 100% packet loss | curl: (7) Failed to connect to 203.0.113.62 port 80 after 0 ms: Couldn't connect to server, code=000 total=0.000130 | 3  100.81.231.201  0.027 ms !X | 100.81.231.201 (isp) | пакети до вузла відхиляються з повідомленням ICMP |
| T5 | 3 packets transmitted, 0 received, 100% packet loss | curl: (28) Failed to connect to 203.0.113.201 port 80 after 5002 ms: Timeout was reached, code=000 total=5.002202 | 6  * | — | пакети до вузла відкидаються без повідомлення |
| T6 | 3 packets transmitted, 0 received, 100% packet loss | curl: (7) Failed to connect to 203.0.113.115 port 80 after 3065 ms: Couldn't connect to server, code=000 total=3.065640 | 6  * | 100.81.231.201 (isp) | вузла з такою адресою немає в мережі одержувача |

Маршрут, що спричиняє петлю (рядок з `lg … route`):

1. Дві адреси не відповідають на `ping` без жодного повідомлення. Як ви розрізнили, яка з них працює, а пакети до якої відкидаються?

2. Чому `curl` отримує відмову від адреси, якої немає в мережі, приблизно через 3 с, а від адреси з фільтрацією — одразу? Що відбувається протягом цих 3 с і на якому вузлі?

3. Для петлі маршрутизації всі повідомлення Time Exceeded у `ping` надходять від одного вузла. Поясніть чому, порахувавши значення TTL на кожному кроці.

4. Для однієї з адрес `traceroute` досягає одержувача, хоча `ping` відповідей не отримує. Чому це можливо? Підказка: чим `traceroute` у Linux перевіряє досягнення одержувача?

## Завдання 6. MTU шляху

Вивід кроків 6.1 і 6.2:

```text
203.0.113.79 via 192.168.8.1 dev eth0 src 192.168.8.54 uid 0 
    cache expires 543sec mtu 1460 
1440 bytes from 203.0.113.79: icmp_seq=1 ttl=62 time=0.117 ms
ping: local error: message too long, mtu=1460
PING 203.0.113.79 (203.0.113.79) 1433(1461) bytes of data.

--- 203.0.113.79 ping statistics ---
1 packets transmitted, 0 received, +1 errors, 100% packet loss, time 0ms

 1?: [LOCALHOST]                      pmtu 1500
 1:  192.168.8.1                                           0.062ms 
 1:  192.168.8.1                                           0.011ms 
 2:  192.168.8.1                                           0.011ms pmtu 1460
 2:  100.81.231.201                                        0.029ms 
 3:  203.0.113.79                                          0.033ms reached
     Resume: pmtu 1460 hops 3 back 3

for s in 1400 1350 1300 1280 1272 1273; do
  printf '%s: ' "$s"; ping -c 1 -W 1 -M do -s "$s" 172.22.132.83 | grep -c 'bytes from'
done | tee -a /lab/work/t6_2_probes.txt
PING 172.22.132.83 (172.22.132.83) 1472(1500) bytes of data.

--- 172.22.132.83 ping statistics ---
2 packets transmitted, 0 received, 100% packet loss, time 1046ms

1400: 0
1350: 0
1300: 0
1280: 1
1272: 1
1273: 1
```

Спроби пошуку межі для `intra`:

| № | Обсяг даних `-s` | Відповідь отримано (1 / 0) |
|---|---|---|
| 1 | 1400 | 0 |
| 2 | 1350 | 0 |
| 3 | 1300 | 0 |
| 4 | 1280 | 1 |
| 5 | 1272 | 1 |
| 6 | 1273 | 1 |

| Показник | `srv` | `intra` |
|---|---|---|
| Найбільший обсяг даних, що проходить | 1432 | 1280 |
| MTU шляху | 1460 | 1308 (1280 байт IP + 28 ICMP заголовків) |
| Вузол, на якому шлях звужується | 192.168.8.1 (home) | 192.168.8.93 |
| Чи надійшло повідомлення Fragmentation Needed | так (From 192.168.8.1 icmp_seq=1 Frag needed and DF set (mtu = 1460)) | ні (пакети відкидаються без повідомлення, через фільтрацію ICMP) |
| Значення `mtu` у `ip route get` після перевірки | 1460 | не вказано (стандартний 1500) |

Вивід кроків 6.3 і 6.4:

```text
srv: received 1000000 bytes
code=200 sent=1000000 time=0.002038
curl: (28) Operation timed out after 10002 milliseconds with 0 bytes received
code=000 sent=65536 time=10.002481

bash: syntax error near unexpected token `newline'
default via 192.168.8.1 dev eth0 
172.22.0.0/16 via 192.168.8.93 dev eth0 
192.168.8.0/25 dev eth0 proto kernel scope link src 192.168.8.54 
curl: (28) Operation timed out after 10002 milliseconds with 0 bytes received
code=000 sent=65536 time=10.002048
```

1. Яке значення MTU має інтерфейс `home`, через який проходить пакет до `srv`? Підтвердіть виводом `lg`.

2. Чому команда з обсягом `M − 27` не надіслала жодного пакета в мережу, а одразу повідомила про помилку?

3. Чому до `intra` повідомлення Fragmentation Needed не надійшло? Наведіть рядок `lg`, що це пояснює.

4. Канал між `home` і `isp` теж вужчий за 1500 байтів, але надсилання 1 МБ на `srv` у кроці 6.3 вдалося. Чому?

5. Чому обмеження MTU маршруту на `pc` у кроці 6.4 усунуло проблему? Які два способи усунення на маршрутизаторі `vpn` були б кращими і чому?

## Висновки

**Що виявилося несподіваним.** Результат, який не збігся з очікуванням, і рядок виводу, де це видно:<br>
Проблема PMTUD blackhole, в заданні 6, під час відправки 1 МБ на intra. Звичайний ping до 172.22.132.83 пройшов нормально, але великий POST-запит застряг на 64 КБ і не виконався по таймауту. Маршрутизатор не надіслав жодного повідомлення про загублений пакет. curl: (28) Operation timed out after 10002 milliseconds with 0 bytes received code=000 sent=65536 time=10.002481

**Яке питання залишилося без відповіді.** Що саме не вдалося пояснити; до якого рядка виводу це стосується; що вже перевірено і що з'ясувати не вдалося:<br>
Який саме максимальний розмір даних проходить до intra і чи пройде 1 МБ після зміни обмеження (завдання 6)? Було перевірено, що 1280 байтів проходить, а 1300 байтів не проходить. Числа між ними не перевірялись, а команду зміни обмеження не було запущено через синтаксичну помилку: bash: syntax error near unexpected token `newline'

## Декларація використання ШІ

Використовувалися інструменти ШІ: так

<!-- Якщо так, заповнити таблицю: один рядок на кожне звернення, що вплинуло на звіт. Промпт наводити дослівно. -->

| № | Інструмент | Промпт (дослівно) | Що використано у звіті і що змінено самостійно |
|---|---|---|---|
| 1 | Gemini 4 Hydrogen | Чому відповідь від `vpn` прийшла з TTL 64, від `srv` — з меншим? | Отриману відповідь було зпрощено і застосовано в завданні 1 |
| 2 | Gemini 4 Hydrogen |  Скільки адрес вашої мережі залишаються вільними для нових вузлів? | Отриману відповідь було застосовано в завданні 1 |
| 3 | Gemini 4 Hydrogen |  |  |
| 4 | Gemini 4 Hydrogen |  |  |
| 5 | Gemini 4 Hydrogen |  |  |
| 6 | Gemini 4 Hydrogen |  |  |
