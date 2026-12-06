from concurrent import futures
import math
import grpc

import primes_pb2
import primes_pb2_grpc


def is_prime_number(n: int) -> bool:
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    limit = math.isqrt(n)
    for d in range(3, limit + 1, 2):
        if n % d == 0:
            return False
    return True


def prime_factorization(n: int) -> str:
    if n <= 1:
        return f"{n}={n}"
    factors = []
    temp = n
    while temp % 2 == 0:
        factors.append(2)
        temp //= 2
    d = 3
    while d * d <= temp:
        while temp % d == 0:
            factors.append(d)
            temp //= d
        d += 2
    if temp > 1:
        factors.append(temp)
    return f"{n}=" + "*".join(str(f) for f in factors)


def generate_first_primes(count: int):
    found = 0
    candidate = 2
    while found < count:
        if is_prime_number(candidate):
            found += 1
            yield found, candidate
        candidate += 1


class PrimeServiceServicer(primes_pb2_grpc.PrimeServiceServicer):
    def IsPrime(self, request, context):
        n = request.n
        prime = is_prime_number(n)
        factorization = "" if prime else prime_factorization(n)
        return primes_pb2.IsPrimeReply(
            n=n,
            is_prime=prime,
            factorization=factorization,
        )

    def FirstPrime(self, request, context):
        n = max(0, request.n)
        for idx, val in generate_first_primes(n):
            if not context.is_active():
                break
            yield primes_pb2.PrimeNumberReply(index=idx, value=val)


def serve(host: str = "[::]", port: int = 50051):
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    primes_pb2_grpc.add_PrimeServiceServicer_to_server(
        PrimeServiceServicer(), server
    )
    server.add_insecure_port(f"{host}:{port}")
    server.start()
    print(f"Serveur gRPC démarré sur {host}:{port} (Ctrl+C pour arrêter)...")
    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        print("\nArrêt du serveur...")
        server.stop(0)


if __name__ == "__main__":
    serve()