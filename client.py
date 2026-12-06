import sys
import grpc

import primes_pb2
import primes_pb2_grpc


def call_is_prime(stub, n: int):
    request = primes_pb2.PrimeRequest(n=n)
    response = stub.IsPrime(request)
    if response.is_prime:
        print(f"-> {response.n} est un nombre premier.")
    else:
        print(f"-> {response.n} n'est pas premier ; {response.factorization}")


def call_first_prime(stub, n: int):
    if n <= 0:
        print("-> Veuillez entrer un entier strictement positif.")
        return
    request = primes_pb2.FirstPrimeRequest(n=n)
    print(f"-> Réception du flux des {n} premiers nombres premiers :")
    values = []
    for item in stub.FirstPrime(request):
        print(f"   [{item.index}] {item.value}")
        values.append(str(item.value))
    print(f"-> Résumé : {', '.join(values)}")


def run_menu(target: str):
    with grpc.insecure_channel(target) as channel:
        stub = primes_pb2_grpc.PrimeServiceStub(channel)
        while True:
            print("\n=== Menu gRPC - Nombres Premiers ===")
            print(f"Cible : {target}")
            print("1. IsPrime(n)    - Tester si n est premier (ou factorisation)")
            print("2. FirstPrime(n) - Recevoir en stream les n premiers nombres premiers")
            print("3. Changer d'adresse serveur (host:port)")
            print("0. Quitter")
            choice = input("Votre choix : ").strip()

            try:
                if choice == "1":
                    n = int(input("Entrez un entier long n : ").strip())
                    call_is_prime(stub, n)
                elif choice == "2":
                    n = int(input("Combien de nombres premiers (n) : ").strip())
                    call_first_prime(stub, n)
                elif choice == "3":
                    new_target = input("Nouvelle cible (ex. localhost:50051) : ").strip()
                    if new_target:
                        run_menu(new_target)
                        return
                elif choice == "0":
                    print("Fermeture du client.")
                    break
                else:
                    print("Choix invalide.")
            except ValueError:
                print("Entrée invalide : veuillez saisir un nombre entier.")
            except grpc.RpcError as e:
                print(f"Erreur gRPC : {e.code()} - {e.details()}")


if __name__ == "__main__":
    default_target = sys.argv[1] if len(sys.argv) > 1 else "localhost:50051"
    run_menu(default_target)