// scripts/deploy_contract.js
async function main() {
    const [deployer] = await ethers.getSigners();
    console.log("Deploying contract with account:", deployer.address);

    const ContractFactory = await ethers.getContractFactory("Greeter");
    const contract = await ContractFactory.deploy("Hello from Hardhat!");
    await contract.deployed();

    console.log("Contract deployed to:", contract.address);
}

main()
    .then(() => process.exit(0))
    .catch((error) => {
        console.error(error);
        process.exit(1);
    });
