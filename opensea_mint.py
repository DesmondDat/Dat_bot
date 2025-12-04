"""
OpenSea NFT Minting Script
Fast and free lazy minting for Ethereum and Base networks
"""

import json
import os
import time
from typing import List, Dict, Optional
from web3 import Web3
from eth_account import Account

class OpenSeaMinter:
    def __init__(
        self,
        private_key: str,
        network: str = "ethereum",
        rpc_url: Optional[str] = None,
        max_gwei: Optional[int] = None
    ):
        self.private_key = private_key
        self.account = Account.from_key(private_key)
        self.network = network.lower()
        self.max_gwei = max_gwei
        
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
        
        self.seaport_addresses = {
            "ethereum": "0x00000000000001ad428e4906ae43d8f9852d0dd6",
            "base": "0x00000000000001ad428e4906ae43d8f9852d0dd6"
        }
        
        print(f"✓ Connected to {network.upper()}")
        print(f"✓ Wallet: {self.account.address}")
        print(f"✓ Balance: {self.w3.from_wei(self.w3.eth.get_balance(self.account.address), 'ether'):.6f} ETH")
    
    def check_gas_price(self) -> Dict:
        try:
            gas_price = self.w3.eth.gas_price
            gas_price_gwei = self.w3.from_wei(gas_price, 'gwei')
            
            return {
                "current_gwei": float(gas_price_gwei),
                "current_wei": str(gas_price),
                "status": "high" if gas_price_gwei > 50 else "medium" if gas_price_gwei > 20 else "low"
            }
        except Exception as e:
            return {"error": str(e)}
    
    def create_lazy_mint_order(
        self,
        collection_address: str,
        token_id: int,
        name: str,
        description: str,
        image_url: str,
        attributes: List[Dict] = None,
        price: Optional[str] = None
    ) -> Dict:
        if self.max_gwei:
            gas_info = self.check_gas_price()
            if "current_gwei" in gas_info and gas_info["current_gwei"] > self.max_gwei:
                return {
                    "success": False,
                    "error": f"Gas price too high: {gas_info['current_gwei']:.2f} Gwei (max: {self.max_gwei} Gwei)"
                }
        
        metadata = {
            "name": name,
            "description": description,
            "image": image_url,
            "attributes": attributes or []
        }
        
        metadata_uri = f"https://api.opensea.io/api/v2/metadata/{collection_address}/{token_id}"
        
        order = {
            "offerer": self.account.address,
            "zone": "0x0000000000000000000000000000000000000000",
            "offer": [{
                "itemType": 2,
                "token": collection_address,
                "identifierOrCriteria": str(token_id),
                "startAmount": "1",
                "endAmount": "1"
            }],
            "consideration": [{
                "itemType": 0,
                "token": "0x0000000000000000000000000000000000000000",
                "identifierOrCriteria": "0",
                "startAmount": price or "0",
                "endAmount": price or "0",
                "recipient": self.account.address
            }],
            "orderType": 0,
            "startTime": str(int(time.time())),
            "endTime": str(int(time.time()) + 86400 * 365),
            "zoneHash": "0x0000000000000000000000000000000000000000000000000000000000000000",
            "salt": str(int(time.time())),
            "conduitKey": "0x0000000000000000000000000000000000000000000000000000000000000000",
            "totalOriginalConsiderationItems": 1,
            "counter": 0
        }
        
        return {
            "success": True,
            "order": order,
            "metadata": metadata,
            "metadata_uri": metadata_uri,
            "token_id": token_id
        }
    
    def batch_lazy_mint(
        self,
        collection_address: str,
        nfts: List[Dict],
        start_token_id: int = 1,
        delay: float = 0.5
    ) -> List[Dict]:
        results = []
        token_id = start_token_id
        
        print(f"\n{'='*60}")
        print(f"Batch Lazy Mint: {len(nfts)} NFTs")
        print(f"{'='*60}")
        
        for i, nft in enumerate(nfts, 1):
            print(f"\n[{i}/{len(nfts)}] Processing: {nft.get('name', f'NFT #{i}')}")
            
            result = self.create_lazy_mint_order(
                collection_address=collection_address,
                token_id=token_id,
                name=nft.get('name', f'NFT #{i}'),
                description=nft.get('description', ''),
                image_url=nft.get('image_url', ''),
                attributes=nft.get('attributes', []),
                price=nft.get('price')
            )
            
            results.append(result)
            
            if result.get('success'):
                print(f"  ✓ Created order for token ID {token_id}")
            else:
                print(f"  ✗ Error: {result.get('error', 'Unknown error')}")
            
            token_id += 1
            
            if i < len(nfts):
                time.sleep(delay)
        
        print(f"\n{'='*60}")
        print(f"✓ Complete: {len([r for r in results if r.get('success')])}/{len(results)} orders created")
        print(f"{'='*60}")
        
        return results


def main():
    PRIVATE_KEY = os.getenv('PRIVATE_KEY', '')
    if not PRIVATE_KEY:
        print("ERROR: Set PRIVATE_KEY environment variable")
        print("Example: export PRIVATE_KEY=your_private_key_here")
        return
    
    network = os.getenv('NETWORK', 'ethereum')
    max_gwei = int(os.getenv('MAX_GWEI', '0')) or None
    
    minter = OpenSeaMinter(
        private_key=PRIVATE_KEY,
        network=network,
        max_gwei=max_gwei
    )
    
    COLLECTION_ADDRESS = os.getenv('COLLECTION_ADDRESS', 'YOUR_COLLECTION_CONTRACT_ADDRESS')
    
    if COLLECTION_ADDRESS == 'YOUR_COLLECTION_CONTRACT_ADDRESS':
        print("\n⚠️  Please set COLLECTION_ADDRESS environment variable")
        return
    
    nfts = [
        {
            "name": "Awesome NFT #1",
            "description": "First in the collection",
            "image_url": "https://example.com/nft1.png",
            "attributes": [
                {"trait_type": "Color", "value": "Blue"},
                {"trait_type": "Rarity", "value": "Rare"}
            ],
            "price": "0.01"
        },
        {
            "name": "Awesome NFT #2",
            "description": "Second in the collection",
            "image_url": "https://example.com/nft2.png",
            "attributes": [
                {"trait_type": "Color", "value": "Red"},
                {"trait_type": "Rarity", "value": "Common"}
            ],
            "price": "0.02"
        }
    ]
    
    results = minter.batch_lazy_mint(
        collection_address=COLLECTION_ADDRESS,
        nfts=nfts,
        start_token_id=1
    )
    
    with open('mint_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\nResults saved to mint_results.json")


if __name__ == "__main__":
    main()
