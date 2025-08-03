# Blockchain Bid System

A decentralized bidding system built with Python and Ethereum smart contracts.

## Prerequisites

Before running the system, users need to install:

1. **Node.js and npm** 
   - Download from: https://nodejs.org/
   - Choose LTS version
   - During installation, check "Automatically install necessary tools"

2. **Hardhat** (after Node.js installation)
   ```bash
   npm install -g hardhat
   ```

## Installation

1. Extract the provided ZIP file containing:
   ```
   BidSystem/
   ├── BidSystem.exe
   ├── start.bat
   ├── my_hardhat_project/
   │   ├── contracts/
   │   ├── artifacts/
   │   └── hardhat.config.js
   └── README.md
   ```

## Running the System

1. Double-click `start.bat`
   - This will start the Hardhat blockchain node
   - Launch the bidding system application

2. Using the System:
   - **Admin Login**
     - Username: `admin`
     - Password: `admin123`
     - Can view all bids
     - Approve/reject bids
   
   - **Vendor Login**
     - Username: `vendor`
     - Password: `vendor123`
     - Submit new bids
     - View bid status

## Troubleshooting

- If you see "node not found" error:
  - Restart your computer after Node.js installation
  - Make sure Node.js is in your PATH

- If Hardhat node fails to start:
  - Open Command Prompt as Administrator
  - Run `npm install -g hardhat` again

## Distribution

To share the system:

1. Zip the entire `Prorotype` folder
2. Share the ZIP file
3. Include this README
4. Recipients must install Node.js before running

## Support

For technical support:
- Email: [bjmbalaka@gmail.com]
- Phone: [+27728864770]

## Security Note

This is a prototype system. In production:
- Change default passwords
- Use secure authentication
- Deploy to a proper blockchain network
