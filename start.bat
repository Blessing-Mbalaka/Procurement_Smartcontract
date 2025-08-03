
@echo off
echo Starting Hardhat node...
start cmd /k "cd my_hardhat_project && npx hardhat node"
timeout /t 5
echo Starting Bid System...
cd dist
BidSystem.exe