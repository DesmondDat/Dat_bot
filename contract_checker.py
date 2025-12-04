"""
Contract Address Checker
Verify and get information about NFT collection contracts
"""

import json
from web3 import Web3
from typing import Dict, Optional, List

class ContractChecker:
    def __init__(self, network: str = "ethereum", rpc_url: Optional[str] = None):
        self.network = network.lower()
        
        rpc_urls = {
            "ethereum": rpc_url or "https://eth.llamarpc.com",
            "base": rpc_url or "https://mainnet.base.org",
            "sepolia": rpc_url or "https://rpc.sepolia.org"
        }
        
        if self.network not in rpc_urls:
            raise ValueError(f"Network must be 'ethereum' or 'base', got '{network}'")
        
        self.rpc_url = rpc_urls[self.network]
        self.w3 = Web3(Web3.HTTPProvider(self.rpc_url))
        
        if not self.w3.is_connected():
            raise ConnectionError(f"Failed to connect to {self.network} network")
        
        self.erc721_abi = [
            {
                "constant": True,
                "inputs": [{"name": "_tokenId", "type": "uint256"}],
                "name": "ownerOf",
                "outputs": [{"name": "", "type": "address"}],
                "type": "function"
            },
            {
                "constant": True,
                "inputs": [],
                "name": "name",
                "outputs": [{"name": "", "type": "string"}],
                "type": "function"
            },
            {
                "constant": True,
                "inputs": [],
                "name": "symbol",
                "outputs": [{"name": "", "type": "string"}],
                "type": "function"
            },
            {
                "constant": True,
                "inputs": [],
                "name": "totalSupply",
                "outputs": [{"name": "", "type": "uint256"}],
                "type": "function"
            },
            {
                "constant": True,
                "inputs": [],
                "name": "maxSupply",
                "outputs": [{"name": "", "type": "uint256"}],
                "type": "function"
            },
            {
                "constant": True,
                "inputs": [],
                "name": "MAX_SUPPLY",
                "outputs": [{"name": "", "type": "uint256"}],
                "type": "function"
            },
            {
                "constant": True,
                "inputs": [{"name": "_owner", "type": "address"}],
                "name": "balanceOf",
                "outputs": [{"name": "", "type": "uint256"}],
                "type": "function"
            },
            {
                "constant": True,
                "inputs": [],
                "name": "owner",
                "outputs": [{"name": "", "type": "address"}],
                "type": "function"
            }
        ]
    
    def is_valid_address(self, address: str) -> bool:
        try:
            return self.w3.is_address(address) and self.w3.is_checksum_address(address)
        except:
            try:
                return self.w3.is_address(address)
            except:
                return False
    
    def is_contract(self, address: str) -> bool:
        if not self.is_valid_address(address):
            return False
        
        try:
            code = self.w3.eth.get_code(address)
            return len(code) > 0
        except:
            return False
    
    def check_contract(self, address: str) -> Dict:
        if not self.is_valid_address(address):
            return {
                "valid": False,
                "error": "Invalid address format"
            }
        
        checksum_address = self.w3.to_checksum_address(address)
        is_contract_deployed = self.is_contract(checksum_address)
        
        result = {
            "valid": True,
            "address": checksum_address,
            "network": self.network.upper(),
            "is_contract": is_contract_deployed,
            "is_erc721": False,
            "contract_info": {}
        }
        
        if is_contract_deployed:
            try:
                contract = self.w3.eth.contract(address=checksum_address, abi=self.erc721_abi)
                
                try:
                    name = contract.functions.name().call()
                    symbol = contract.functions.symbol().call()
                    
                    result["is_erc721"] = True
                    result["contract_info"] = {
                        "name": name,
                        "symbol": symbol
                    }
                    
                    try:
                        total_supply = contract.functions.totalSupply().call()
                        result["contract_info"]["total_supply"] = total_supply
                    except:
                        pass
                    
                    try:
                        max_supply = contract.functions.maxSupply().call()
                        max_uint256 = 2**256 - 1
                        if max_supply == 0 or (max_supply >= max_uint256 - 1000):
                            result["contract_info"]["is_open_edition"] = True
                            result["contract_info"]["max_supply"] = None
                        else:
                            result["contract_info"]["is_open_edition"] = False
                            result["contract_info"]["max_supply"] = max_supply
                            if 'total_supply' in result["contract_info"]:
                                remaining = max_supply - result["contract_info"]["total_supply"]
                                result["contract_info"]["remaining_supply"] = remaining
                    except:
                        try:
                            max_supply_raw = contract.functions.MAX_SUPPLY().call()
                            max_uint256 = 2**256 - 1
                            if max_supply_raw == 0 or (max_supply_raw >= max_uint256 - 1000):
                                result["contract_info"]["is_open_edition"] = True
                                result["contract_info"]["max_supply"] = None
                            else:
                                result["contract_info"]["is_open_edition"] = False
                                result["contract_info"]["max_supply"] = max_supply_raw
                                if 'total_supply' in result["contract_info"]:
                                    remaining = max_supply_raw - result["contract_info"]["total_supply"]
                                    result["contract_info"]["remaining_supply"] = remaining
                        except:
                            result["contract_info"]["is_open_edition"] = True
                            result["contract_info"]["max_supply"] = None
                    
                    try:
                        owner = contract.functions.owner().call()
                        result["contract_info"]["owner"] = owner
                    except:
                        pass
                        
                except Exception as e:
                    result["contract_info"]["error"] = f"Not an ERC721 contract or missing functions: {str(e)}"
                    
            except Exception as e:
                result["contract_info"]["error"] = str(e)
        
        return result
    
    def print_contract_info(self, address: str):
        info = self.check_contract(address)
        
        print(f"\n{'='*60}")
        print(f"Contract Checker - {info.get('network', 'UNKNOWN')}")
        print(f"{'='*60}")
        
        if not info.get("valid"):
            print(f"❌ {info.get('error', 'Invalid address')}")
            return
        
        print(f"\nAddress: {info['address']}")
        print(f"Valid Address: ✓")
        print(f"Is Contract: {'✓' if info['is_contract'] else '✗'}")
        
        if info['is_contract']:
            if info['is_erc721']:
                print(f"ERC721 NFT Contract: ✓")
                contract_info = info['contract_info']
                print(f"\nContract Information:")
                print(f"  Name: {contract_info.get('name', 'N/A')}")
                print(f"  Symbol: {contract_info.get('symbol', 'N/A')}")
                
                if 'total_supply' in contract_info:
                    total = contract_info['total_supply']
                    print(f"  Total Supply (Minted): {total:,}")
                
                is_open_edition = contract_info.get('is_open_edition', False)
                
                if is_open_edition:
                    print(f"  Edition Type: OPEN EDITION (Unlimited)")
                    print(f"  Remaining Supply: Unlimited")
                    if 'total_supply' in contract_info:
                        print(f"  Status: {contract_info['total_supply']:,} NFTs minted (no limit)")
                elif 'max_supply' in contract_info and contract_info['max_supply'] is not None:
                    max_supply = contract_info['max_supply']
                    print(f"  Edition Type: Limited Edition")
                    print(f"  Max Supply: {max_supply:,}")
                    
                    if 'remaining_supply' in contract_info:
                        remaining = contract_info['remaining_supply']
                        percentage = (contract_info['total_supply'] / max_supply * 100) if max_supply > 0 else 0
                        print(f"  Remaining Supply: {remaining:,}")
                        print(f"  Progress: {percentage:.2f}% minted")
                else:
                    print(f"  Edition Type: Unknown (maxSupply not available)")
                
                if 'owner' in contract_info:
                    print(f"  Owner: {contract_info['owner']}")
            else:
                print(f"ERC721 NFT Contract: ✗")
                if 'error' in info['contract_info']:
                    print(f"  Note: {info['contract_info']['error']}")
        else:
            print(f"\n⚠️  This address is not a deployed contract")
            print(f"   It may be an EOA (Externally Owned Account)")
        
        print(f"{'='*60}\n")
        
        return info


def main():
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python contract_checker.py <contract_address> [network]")
        print("Example: python contract_checker.py 0x1234... ethereum")
        return
    
    address = sys.argv[1]
    network = sys.argv[2].lower() if len(sys.argv) > 2 else "ethereum"
    
    try:
        checker = ContractChecker(network=network)
        checker.print_contract_info(address)
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    main()


