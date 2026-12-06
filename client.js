const path = require("path");
const readline = require("readline");
const grpc = require("@grpc/grpc-js");
const protoLoader = require("@grpc/proto-loader");

const PROTO_PATH = path.resolve(__dirname, "..", "primes.proto");

const packageDefinition = protoLoader.loadSync(PROTO_PATH, {
  keepCase: true,
  longs: String,
  enums: String,
  defaults: true,
  oneofs: true,
});

const primesProto = grpc.loadPackageDefinition(packageDefinition).primes;

function createClient(target) {
  return new primesProto.PrimeService(
    target,
    grpc.credentials.createInsecure()
  );
}

function callIsPrime(client, n) {
  return new Promise((resolve, reject) => {
    client.IsPrime({ n: String(n) }, (err, response) => {
      if (err) return reject(err);
      if (response.is_prime) {
        console.log(`-> [Node.js] ${response.n} est un nombre premier.`);
      } else {
        console.log(
          `-> [Node.js] ${response.n} n'est pas premier ; ${response.factorization}`
        );
      }
      resolve();
    });
  });
}

function callFirstPrime(client, n) {
  return new Promise((resolve, reject) => {
    if (n <= 0) {
      console.log("-> Veuillez entrer un entier strictement positif.");
      return resolve();
    }
    console.log(
      `-> [Node.js] Réception du flux des ${n} premiers nombres premiers :`
    );
    const values = [];
    const stream = client.FirstPrime({ n: String(n) });

    stream.on("data", (item) => {
      console.log(`   [${item.index}] ${item.value}`);
      values.push(item.value);
    });

    stream.on("end", () => {
      console.log(`-> Résumé : ${values.join(", ")}`);
      resolve();
    });

    stream.on("error", (err) => {
      reject(err);
    });
  });
}

function ask(rl, question) {
  return new Promise((resolve) => rl.question(question, resolve));
}

async function main() {
  let target = process.argv[2] || "localhost:50051";
  let client = createClient(target);
  const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout,
  });

  try {
    while (true) {
      console.log("\n=== Menu gRPC (Client Node.js) - Nombres Premiers ===");
      console.log(`Cible : ${target}`);
      console.log("1. IsPrime(n)    - Tester si n est premier (ou factorisation)");
      console.log(
        "2. FirstPrime(n) - Recevoir en stream les n premiers nombres premiers"
      );
      console.log("3. Changer d'adresse serveur (host:port)");
      console.log("0. Quitter");

      const choice = (await ask(rl, "Votre choix : ")).trim();

      if (choice === "1") {
        const raw = (await ask(rl, "Entrez un entier long n : ")).trim();
        const n = Number(raw);
        if (!Number.isInteger(n)) {
          console.log("Entrée invalide : veuillez saisir un entier.");
          continue;
        }
        await callIsPrime(client, n);
      } else if (choice === "2") {
        const raw = (
          await ask(rl, "Combien de nombres premiers (n) : ")
        ).trim();
        const n = Number(raw);
        if (!Number.isInteger(n)) {
          console.log("Entrée invalide : veuillez saisir un entier.");
          continue;
        }
        await callFirstPrime(client, n);
      } else if (choice === "3") {
        const newTarget = (
          await ask(rl, "Nouvelle cible (ex. 127.0.0.1:50051) : ")
        ).trim();
        if (newTarget) {
          client.close();
          target = newTarget;
          client = createClient(target);
        }
      } else if (choice === "0") {
        console.log("Fermeture du client Node.js.");
        break;
      } else {
        console.log("Choix invalide.");
      }
    }
  } catch (err) {
    console.error("Erreur gRPC :", err.message || err);
  } finally {
    client.close();
    rl.close();
  }
}

main();