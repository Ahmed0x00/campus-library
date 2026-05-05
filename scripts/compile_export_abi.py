import json
import os
from solcx import compile_standard, install_solc

def compile_contracts():
    print("Installing solc...")
    install_solc("0.8.19")

    contracts_dir = os.path.join(os.path.dirname(__file__), "..", "contracts")
    abis_dir = os.path.join(os.path.dirname(__file__), "..", "abis")

    with open(os.path.join(contracts_dir, "LibraryRegistry.sol"), "r") as file:
        library_registry_file = file.read()

    with open(os.path.join(contracts_dir, "LibraryCoin.sol"), "r") as file:
        library_coin_file = file.read()

    with open(os.path.join(contracts_dir, "Migrations.sol"), "r") as file:
        migrations_file = file.read()

    print("Compiling contracts...")
    compiled_sol = compile_standard(
        {
            "language": "Solidity",
            "sources": {
                "LibraryRegistry.sol": {"content": library_registry_file},
                "LibraryCoin.sol": {"content": library_coin_file},
                "Migrations.sol": {"content": migrations_file},
            },
            "settings": {
                "optimizer": {
                    "enabled": True,
                    "runs": 200
                },
                "viaIR": True,
                "outputSelection": {
                    "*": {
                        "*": ["abi", "metadata", "evm.bytecode", "evm.bytecode.sourceMap"]
                    }
                }
            },
        },
        solc_version="0.8.19",
    )

    print("Exporting ABIs and Bytecode...")
    
    # LibraryRegistry
    registry_data = compiled_sol["contracts"]["LibraryRegistry.sol"]["LibraryRegistry"]
    with open(os.path.join(abis_dir, "LibraryRegistry.json"), "w") as file:
        json.dump({
            "abi": registry_data["abi"],
            "bytecode": registry_data["evm"]["bytecode"]["object"]
        }, file, indent=4)

    # LibraryCoin
    coin_data = compiled_sol["contracts"]["LibraryCoin.sol"]["LibraryCoin"]
    with open(os.path.join(abis_dir, "LibraryCoin.json"), "w") as file:
        json.dump({
            "abi": coin_data["abi"],
            "bytecode": coin_data["evm"]["bytecode"]["object"]
        }, file, indent=4)

    # Migrations
    migrations_data = compiled_sol["contracts"]["Migrations.sol"]["Migrations"]
    with open(os.path.join(abis_dir, "Migrations.json"), "w") as file:
        json.dump({
            "abi": migrations_data["abi"],
            "bytecode": migrations_data["evm"]["bytecode"]["object"]
        }, file, indent=4)

    print("Done!")

if __name__ == "__main__":
    compile_contracts()
