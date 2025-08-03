from web3 import Web3
from requests.exceptions import ConnectionError
import json
import os
import sys


class BlockchainManager:
    def __init__(self):
        try:
            # Connect to local Hardhat node
            self.w3 = Web3(Web3.HTTPProvider('http://127.0.0.1:8545'))
            if not self.w3.is_connected():
                raise ConnectionError("Cannot connect to Hardhat node")
            
            # Verify Hardhat project exists
            if not os.path.exists('my_hardhat_project'):
                raise FileNotFoundError("Hardhat project directory not found")
                
            # Load contract ABI and address
            contract_path = 'my_hardhat_project/artifacts/contracts/Bids.sol/Bids.json'
            if not os.path.exists(contract_path):
                raise FileNotFoundError("Contract artifacts not found. Please compile contract first.")
                
            with open(contract_path) as f:
                contract_json = json.load(f)
            self.contract_abi = contract_json['abi']
            
            # Contract address will be set after deployment
            self.contract_address = None
            self.contract = None
            print("[BLOCKCHAIN] Successfully connected to Hardhat node")
            
        except ConnectionError as e:
            print("[ERROR] Failed to connect to Hardhat node. Is it running?")
            print("Run 'npx hardhat node' in the project directory")
            raise
        except Exception as e:
            print(f"[ERROR] Blockchain initialization failed: {str(e)}")
            raise
        
    def deploy_contract(self):
        """Deploy the Bids contract"""
        try:
            with open('my_hardhat_project/artifacts/contracts/Bids.sol/Bids.json') as f:
                contract_json = json.load(f)
            
            Contract = self.w3.eth.contract(
                abi=self.contract_abi,
                bytecode=contract_json['bytecode']
            )
            
            # Get the first account from Hardhat
            account = self.w3.eth.accounts[0]
            
            # Deploy contract
            tx_hash = Contract.constructor().transact({'from': account})
            tx_receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            
            self.contract_address = tx_receipt.contractAddress
            self.contract = self.w3.eth.contract(
                address=self.contract_address,
                abi=self.contract_abi
            )
            
            return True
            
        except Exception as e:
            print(f"[ERROR] Contract deployment failed: {str(e)}")
            return False
            
    def submit_bid(self, price):
        """Submit a bid to the blockchain"""
        try:
            account = self.w3.eth.accounts[0]
            tx_hash = self.contract.functions.submitBid(
                int(price * 100)  # Convert to cents for integer storage
            ).transact({'from': account})
            
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            return receipt.transactionHash.hex()
            
        except Exception as e:
            print(f"[ERROR] Bid submission failed: {str(e)}")
            return None
            
    def update_bid_status(self, bid_id, status):
        """Update bid status on the blockchain"""
        try:
            account = self.w3.eth.accounts[0]
            tx_hash = self.contract.functions.updateBidStatus(
                bid_id, status
            ).transact({'from': account})
            
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            return receipt.transactionHash.hex()
            
        except Exception as e:
            print(f"[ERROR] Status update failed: {str(e)}")
            return None