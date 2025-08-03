import tkinter as tk
from tkinter import messagebox, ttk
import subprocess
import os
import shutil
import webbrowser
import json
from datetime import datetime
import sys
import time



class SetupWizard:
    def __init__(self, root):
        self.root = root
        self.root.title("Blockchain Environment Setup Wizard")
        self.root.geometry("500x400")

        self.status_label = ttk.Label(root, text="Welcome to the Setup Wizard", wraplength=450)
        self.status_label.pack(pady=20)

        self.progress = ttk.Progressbar(root, length=300, mode='determinate')
        self.progress.pack(pady=10)

        self.start_btn = ttk.Button(root, text="Start Setup", command=self.run_setup)
        self.start_btn.pack(pady=10)

        self.login_btn = ttk.Button(root, text="Login", command=self.show_login, state="disabled")
        self.login_btn.pack(pady=10)

        self.vscode_var = tk.IntVar()
        tk.Checkbutton(root, text="Install VS Code", variable=self.vscode_var).pack()

    def run_setup(self):
        print("[INFO] Setup started...")
        self.start_btn.config(state="disabled")
        self.update_status("Checking Python...")
        self.progress.step(10)
        self.root.update()

        if not self.check_node():
            self.update_status("⚠️ Setup interrupted - Node.js required")
            self.start_btn.config(state="normal")
            return

        self.setup_hardhat()

        if self.vscode_var.get():
            self.install_vscode()

        self.update_status("✅ Setup Complete.")
        self.login_btn.config(state="normal")
        print("[INFO] Setup completed.")

    def update_status(self, text):
        print(f"[STATUS] {text}")
        self.status_label.config(text=text)
        self.root.update()

    def check_node(self):
        self.update_status("Checking Node.js...")
        try:
            # First check if node is in PATH
            node_path = shutil.which("node")
            if not node_path:
                print("[WARN] Node.js not found in PATH")
                self.update_status("⚠️ Node.js not found")
                self._handle_missing_node()
                return False
                
            # Try to get version only if node exists
            result = subprocess.run(
                ["node", "-v"],
                capture_output=True,
                text=True,
                shell=True  # Add shell=True for Windows
            )
            
            if result.returncode != 0:
                raise subprocess.CalledProcessError(result.returncode, ["node", "-v"])
                
            version = result.stdout.strip()
            print(f"[INFO] Node.js {version} found")
            
            # Version check logic
            version_num = version.lstrip('v').split('.')
            major_version = int(version_num[0])
            
            if major_version < 14:
                print(f"[WARN] Node.js version {version} too old")
                messagebox.showwarning(
                    "Node.js Update Required",
                    f"Current Node.js version ({version}) is too old.\n" +
                    "Please install version 14 or higher."
                )
                return False
                
            self.update_status(f"✅ Node.js {version} verified")
            return True
            
        except (FileNotFoundError, subprocess.CalledProcessError) as e:
            print(f"[ERROR] Node.js check failed: {str(e)}")
            self.update_status("❌ Error checking Node.js")
            messagebox.showerror(
                "Error",
                "Failed to verify Node.js installation.\n" +
                "Please ensure Node.js is properly installed and in your PATH."
            )
            return False
            
    def _handle_missing_node(self):
        """Helper method to handle missing Node.js installation"""
        messagebox.showwarning(
            "Node.js Required",
            "Node.js is not installed or not found in system PATH.\n\n" +
            "1. Download Node.js from https://nodejs.org\n" +
            "2. Install Node.js (LTS version recommended)\n" +
            "3. Restart this application\n\n" +
            "Make sure to check 'Add to PATH' during installation."
        )
        
        if messagebox.askyesno(
            "Download Node.js", 
            "Would you like to open the Node.js download page?"
        ):
            webbrowser.open("https://nodejs.org")

    def setup_hardhat(self):
        self.update_status("Checking for Hardhat...")
        print("[STEP] Checking if Hardhat is globally available...")

        try:
            # Check for npm first
            if not shutil.which("npm"):
                raise FileNotFoundError("npm command not found")

            # Check for npx
            if not shutil.which("npx"):
                raise FileNotFoundError("npx command not found")

            # Try to verify hardhat
            result = subprocess.run(
                ["npx", "hardhat", "--version"],
                capture_output=True,
                text=True,
                shell=True  # Add shell=True for Windows
            )
            
            if result.returncode == 0:
                version = result.stdout.strip()
                self.update_status(f"✅ Hardhat available: {version}")
                print(f"[OK] Hardhat already installed: {version}")
                return True
                
        except (FileNotFoundError, subprocess.CalledProcessError) as e:
            print(f"[WARN] Hardhat check failed: {str(e)}")
        
        # If we get here, Hardhat needs to be installed
        try:
            self.update_status("Installing Hardhat globally...")
            print("[ACTION] Installing Hardhat globally...")
            
            subprocess.run(
                ["npm", "install", "-g", "hardhat"],
                check=True,
                shell=True,  # Add shell=True for Windows
                capture_output=True
            )
            
            self.update_status("✅ Hardhat installed globally")
            return True
            
        except Exception as e:
            self.update_status("❌ Failed to install Hardhat")
            print(f"[ERROR] Hardhat installation failed: {str(e)}")
            messagebox.showerror(
                "Error",
                "Failed to install Hardhat.\n" +
                "Please ensure npm is installed and try again."
            )
            return False

        project_path = "my_hardhat_project"
        if not os.path.exists(project_path):
            os.mkdir(project_path)
            self.update_status("📦 Initializing Hardhat project...")
            print(f"[INIT] Creating Hardhat project in {project_path}...")

            subprocess.run(["npm", "init", "-y"], cwd=project_path, check=True)
            subprocess.run(["npm", "install", "--save-dev", "hardhat"], cwd=project_path, check=True)

            subprocess.run(["npx", "hardhat"], cwd=project_path, shell=True)
            subprocess.run(["npm", "install", "@nomiclabs/hardhat-ethers", "ethers"], cwd=project_path, check=True)

            self.update_status("✅ Hardhat project created successfully.")
            print("[DONE] Hardhat project initialized.")
        else:
            self.update_status("✅ Hardhat project already exists.")
            print("[SKIP] Project folder already exists.")

    def install_vscode(self):
        self.update_status("Checking for VS Code...")
        if shutil.which("code") is None:
            self.update_status("Installing VS Code (requires manual confirmation)...")
            print("[WARN] VS Code not found.")
            messagebox.showinfo("Manual Step", "Please download and install VS Code from https://code.visualstudio.com/")
        else:
            self.update_status("VS Code is already installed.")
            print("[INFO] VS Code is already installed.")

    def show_login(self):
        print("[INFO] Showing login screen...")
        self.root.destroy()
        BidDatabase.initialize() #Initialize blockchain connection
        show_login_screen()


# ----- Login Page -----
def logout(current_window):
    """Handle logout and return to login screen"""
    print("[LOGOUT] User logging out...")
    current_window.destroy()
    show_login_screen()

def show_login_screen():
    login = tk.Tk()
    login.title("Login")
    login.geometry("400x300")

    tk.Label(login, text="Username").pack(pady=5)
    username_entry = tk.Entry(login)
    username_entry.pack()

    tk.Label(login, text="Password").pack(pady=5)
    password_entry = tk.Entry(login, show="*")
    password_entry.pack()

    def attempt_login():
        user = username_entry.get()
        pwd = password_entry.get()

        print(f"[LOGIN] Attempted login as: {user}")

        if user == "admin" and pwd == "admin123":
            print("[LOGIN] Admin login successful.")
            login.destroy()
            show_admin_interface()
        elif user == "vendor" and pwd == "vendor123":
            print("[LOGIN] Vendor login successful.")
            login.destroy()
            show_vendor_interface()
        else:
            print("[LOGIN] Login failed.")
            messagebox.showerror("Login Failed", "Invalid credentials.")

    tk.Button(login, text="Login", command=attempt_login).pack(pady=20)
    login.mainloop()


# ----- Admin Interface -----
def show_admin_interface():
    print("[DASHBOARD] Admin dashboard opened.")
    win = tk.Tk()
    win.title("Admin Dashboard")
    win.geometry("800x600")

    # Add top frame for header and logout
    header_frame = ttk.Frame(win)
    header_frame.pack(fill=tk.X, padx=20, pady=10)

    ttk.Label(header_frame, text="Admin Dashboard").pack(side=tk.LEFT)
    logout_btn = ttk.Button(header_frame, text="Logout", command=lambda: logout(win))
    logout_btn.pack(side=tk.RIGHT)

    ttk.Label(win, text="Review Submitted Bids").pack(pady=10)
    
    # Create table
    columns = ("Price", "Timestamp", "Status", "Transaction Hash", "Action")
    tree = ttk.Treeview(win, columns=columns, show="headings")
    
    # Configure columns
    tree.heading("Price", text="Price")
    tree.heading("Timestamp", text="Timestamp")
    tree.heading("Status", text="Status")
    tree.heading("Transaction Hash", text="Transaction Hash")
    tree.heading("Action", text="Action")
    
    tree.column("Price", width=100)
    tree.column("Timestamp", width=150)
    tree.column("Status", width=100)
    tree.column("Transaction Hash", width=200)
    tree.column("Action", width=100)
    
    tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

    def toggle_status(item_id):
        bid_index = int(item_id[1:]) - 1  # Convert tree item ID to list index
        current_status = BidDatabase.get_bids()[bid_index]["status"]
        new_status = "Approved" if current_status == "Pending" else "Pending"
        
        # Update status in database
        BidDatabase.update_status(bid_index, new_status)
        refresh_table()
        print(f"[ADMIN] Bid status changed to: {new_status}")

    def refresh_table():
        for item in tree.get_children():
            tree.delete(item)
        for i, bid in enumerate(BidDatabase.get_bids()):
            item_id = tree.insert("", tk.END, values=(
                f"${bid['price']:.2f}",
                bid['timestamp'],
                bid['status'],
                bid.get('tx_hash', 'N/A'),  # Show transaction hash if available
                "Toggle Status"
            ))
            # Bind click event to the item
            tree.tag_bind(item_id, '<Double-1>', 
                         lambda e, id=item_id: toggle_status(id))

    refresh_btn = ttk.Button(win, text="Refresh", command=refresh_table)
    refresh_btn.pack(pady=10)

    # Instructions label
    ttk.Label(win, 
              text="Double-click any row to toggle bid status between Pending and Approved",
              font=("Arial", 10, "italic")).pack(pady=5)

    # Initial table population
    refresh_table()

    win.mainloop()


# ----- Vendor Interface -----
def show_vendor_interface():
    print("[DASHBOARD] Vendor portal opened.")
    win = tk.Tk()
    win.title("Vendor Portal")
    win.geometry("800x600")  # Made window larger to accommodate table

    # Add top frame for header and logout
    header_frame = ttk.Frame(win)
    header_frame.pack(fill=tk.X, padx=20, pady=10)

    ttk.Label(header_frame, text="Vendor Portal").pack(side=tk.LEFT)
    logout_btn = ttk.Button(header_frame, text="Logout", command=lambda: logout(win))
    logout_btn.pack(side=tk.RIGHT)

    # Left side - Submit form
    submit_frame = ttk.Frame(win)
    submit_frame.pack(side=tk.LEFT, padx=20, pady=20, fill=tk.Y)

    ttk.Label(submit_frame, text="Submit your asset price").pack(pady=5)
    price_entry = ttk.Entry(submit_frame)
    price_entry.pack(pady=5)

    # Right side - Bids table
    table_frame = ttk.Frame(win)
    table_frame.pack(side=tk.RIGHT, padx=20, pady=20, fill=tk.BOTH, expand=True)

    ttk.Label(table_frame, text="Submitted Bids").pack(pady=5)
    
    # Create table
    columns = ("Price", "Timestamp", "Status", "Transaction Hash")
    tree = ttk.Treeview(table_frame, columns=columns, show="headings")
    
    # Configure columns
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=100)
    
    tree.pack(fill=tk.BOTH, expand=True)

    def refresh_table():
        # Clear existing items
        for item in tree.get_children():
            tree.delete(item)
        # Populate with bids
        for bid in BidDatabase.get_bids():
            tree.insert("", tk.END, values=(
                f"${bid['price']:.2f}",
                bid['timestamp'],
                bid['status'],
                bid.get('tx_hash', 'N/A')  # Show transaction hash if available
            ))

    def submit_price():
        try:
            price = float(price_entry.get())
            print(f"[SUBMIT] Vendor submitted price: {price}")
            if price > 1000:
                print("[SUBMIT] Price too high — rejected.")
                messagebox.showwarning("Rejected", "Price too high. Please revise.")
            else:
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                BidDatabase.add_bid(price, timestamp)
                print("[SUBMIT] Price accepted.")
                messagebox.showinfo("Submitted", "Price submitted successfully!")
                price_entry.delete(0, tk.END)  # Clear entry
                refresh_table()  # Update table
        except ValueError:
            print("[ERROR] Invalid price input.")
            messagebox.showerror("Error", "Enter a valid number")

    submit_btn = ttk.Button(submit_frame, text="Submit", command=submit_price)
    submit_btn.pack(pady=10)

    # Initial table population
    refresh_table()

    win.mainloop()


# ----- Bid Database -----
class BidDatabase:
    _bids = []
    _filename = "bids.json"
    _blockchain = None
    
    @classmethod
    def initialize(cls):
        """Initialize blockchain connection"""
        from blockchain_manager import BlockchainManager
        if not cls._is_node_running():
            subprocess.Popen(["npx", "hardhat", "node"], cwd="my_hardhat_project", shell=True)
            time.sleep(5)
        cls._blockchain = BlockchainManager()
        if cls._blockchain.deploy_contract():
            print("[BLOCKCHAIN] Smart contract deployed successfully")
        else:
            print("[ERROR] Failed to deploy smart contract")

    @staticmethod
    def _is_node_running():
        import requests
        try:
            r = requests.get("http://127.0.0.1:8545", timeout=1)
            return r.status_code == 200
        except:
            return False



    @classmethod
    def add_bid(cls, price, timestamp):
        """Add bid to both local storage and blockchain"""
        # Submit to blockchain first
        tx_hash = cls._blockchain.submit_bid(price)
        
        if tx_hash:
            # Add to local storage with transaction hash
            cls._bids.append({
                "price": price,
                "timestamp": timestamp,
                "status": "Pending",
                "tx_hash": tx_hash
            })
            cls.save_bids()
            print(f"[BLOCKCHAIN] Bid recorded with tx: {tx_hash}")
            return True
        return False

    @classmethod
    def update_status(cls, index, new_status):
        """Update status in both local storage and blockchain"""
        if 0 <= index < len(cls._bids):
            tx_hash = cls._blockchain.update_bid_status(index, new_status)
            if tx_hash:
                cls._bids[index]["status"] = new_status
                cls._bids[index]["status_tx"] = tx_hash
                cls.save_bids()
                print(f"[BLOCKCHAIN] Status updated with tx: {tx_hash}")
                return True
        return False

    @classmethod
    def load_bids(cls):
        try:
            with open(cls._filename, 'r') as f:
                cls._bids = json.load(f)
            print("[DATABASE] Loaded bids from file")
        except FileNotFoundError:
            cls._bids = []
            print("[DATABASE] No existing bids found")

    @classmethod
    def save_bids(cls):
        with open(cls._filename, 'w') as f:
            json.dump(cls._bids, f)
        print("[DATABASE] Saved bids to file")

    @classmethod
    def get_bids(cls):
        cls.load_bids()  # Load latest bids before returning
        return cls._bids

    @classmethod
    def update_status(cls, index, new_status):
        """Update the status of a bid at the given index"""
        cls.load_bids()  # Ensure we have latest data
        if 0 <= index < len(cls._bids):
            cls._bids[index]["status"] = new_status
            cls.save_bids()
            print(f"[DATABASE] Updated bid {index} status to {new_status}")
        else:
            print(f"[ERROR] Invalid bid index: {index}")


# ----- Run Wizard -----
if __name__ == "__main__":
    print("[BOOT] Launching setup wizard...")
    root = tk.Tk()
    app = SetupWizard(root)
    root.mainloop()
