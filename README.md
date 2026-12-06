# TP gRPC 

Interopérabilité entre un serveur gRPC en Python et deux clients (Python et Node.js).

## 1. Environnement et compilation `.proto`

```bash
python -m venv .venv
.venv/Scripts/activate
.venv/Scripts/python.exe -m pip install --upgrade pip grpcio grpcio-tools
.venv/Scripts/python.exe -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. primes.proto
ls -la primes_pb2.py primes_pb2_grpc.py
```

Résultat : génération de `primes_pb2.py` et `primes_pb2_grpc.py`.

## 2. Serveur gRPC (Python)

```bash
.venv/Scripts/python.exe server.py
```

Résultat :

```text
Serveur gRPC démarré sur [::]:50051 (Ctrl+C pour arrêter)...
```

## 3. Client 1 (Python)

```bash
.venv/Scripts/python.exe client.py
```

Résultat :

```text
Votre choix : 1
Entrez un entier long n : 25
-> 25 n'est pas premier ; 25=5*5

Votre choix : 1
Entrez un entier long n : 27
-> 27 n'est pas premier ; 27=3*3*3

Votre choix : 1
Entrez un entier long n : 29
-> 29 est un nombre premier.

Votre choix : 2
Combien de nombres premiers (n) : 5
-> Réception du flux des 5 premiers nombres premiers :
   [1] 2
   [2] 3
   [3] 5
   [4] 7
   [5] 11
-> Résumé : 2, 3, 5, 7, 11
```

## 4. Client 2 (Node.js)

```bash
mkdir -p client_js && cd client_js
npm init -y
npm install @grpc/grpc-js @grpc/proto-loader
node client.js
```

Résultat :

```text
Votre choix : 1
Entrez un entier long n : 100
-> [Node.js] 100 n'est pas premier ; 100=2*2*5*5

Votre choix : 2
Combien de nombres premiers (n) : 6
-> [Node.js] Réception du flux des 6 premiers nombres premiers :
   [1] 2
   [2] 3
   [3] 5
   [4] 7
   [5] 11
   [6] 13
-> Résumé : 2, 3, 5, 7, 11, 13
```