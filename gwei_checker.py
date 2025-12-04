"""
Gwei Price Checker
Check current gas prices and get recommended Gwei ranges for Ethereum and Base
"""

import json
from web3 import Web3
from typing import Dict, Optional

class GweiChecker:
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
    
    def get_gas_prices(self) -> Dict:
        try:
            latest_block = self.w3.eth.get_block('latest')
            base_fee = latest_block.get('baseFeePerGas', 0)
            
            gas_price = self.w3.eth.gas_price
            gas_price_gwei = float(self.w3.from_wei(gas_price, 'gwei'))
            
            pending_block = self.w3.eth.get_block('pending', full_transactions=True)
            if pending_block and pending_block.get('transactions'):
                pending_gas_prices = [
                    float(self.w3.from_wei(tx.get('gasPrice', 0), 'gwei'))
                    for tx in pending_block['transactions']
                    if tx.get('gasPrice')
                ]
                if pending_gas_prices:
                    avg_pending = sum(pending_gas_prices) / len(pending_gas_prices)
                    min_pending = min(pending_gas_prices)
                    max_pending = max(pending_gas_prices)
                else:
                    avg_pending = gas_price_gwei
                    min_pending = gas_price_gwei
                    max_pending = gas_price_gwei
            else:
                avg_pending = gas_price_gwei
                min_pending = gas_price_gwei
                max_pending = gas_price_gwei
            
            base_fee_gwei = float(self.w3.from_wei(base_fee, 'gwei')) if base_fee else gas_price_gwei
            
            return {
                "network": self.network.upper(),
                "current_gwei": round(gas_price_gwei, 2),
                "base_fee_gwei": round(base_fee_gwei, 2),
                "pending_avg_gwei": round(avg_pending, 2),
                "pending_min_gwei": round(min_pending, 2),
                "pending_max_gwei": round(max_pending, 2),
                "recommendations": self._get_recommendations(gas_price_gwei, avg_pending)
            }
        except Exception as e:
            return {"error": str(e), "network": self.network.upper()}
    
    def _get_recommendations(self, current: float, pending_avg: float) -> Dict:
        safe_low = max(1, int(current * 0.9))
        standard = int(current * 1.0)
        fast = int(current * 1.1)
        fastest = int(current * 1.2)
        
        if pending_avg > current:
            standard = int(pending_avg * 0.95)
            fast = int(pending_avg * 1.0)
            fastest = int(pending_avg * 1.1)
        
        status = "low"
        if current > 50:
            status = "high"
        elif current > 20:
            status = "medium"
        
        return {
            "status": status,
            "safe_low": safe_low,
            "standard": standard,
            "fast": fast,
            "fastest": fastest,
            "recommended_range": f"{safe_low}-{fast}",
            "for_speed": fastest
        }
    
    def print_gas_info(self):
        info = self.get_gas_prices()
        
        if "error" in info:
            print(f"❌ Error: {info['error']}")
            return
        
        print(f"\n{'='*60}")
        print(f"Gas Price Information - {info['network']}")
        print(f"{'='*60}")
        print(f"\nCurrent Gas Price: {info['current_gwei']} Gwei")
        if info.get('base_fee_gwei'):
            print(f"Base Fee: {info['base_fee_gwei']} Gwei")
        print(f"\nPending Transactions:")
        print(f"  Average: {info['pending_avg_gwei']} Gwei")
        print(f"  Min: {info['pending_min_gwei']} Gwei")
        print(f"  Max: {info['pending_max_gwei']} Gwei")
        
        rec = info['recommendations']
        print(f"\n{'='*60}")
        print(f"Recommended Gwei Ranges")
        print(f"{'='*60}")
        print(f"Status: {rec['status'].upper()}")
        print(f"\nSafe Low:  {rec['safe_low']} Gwei (may be slow)")
        print(f"Standard:  {rec['standard']} Gwei (recommended)")
        print(f"Fast:      {rec['fast']} Gwei (faster confirmation)")
        print(f"Fastest:   {rec['fastest']} Gwei (maximum speed)")
        print(f"\nRecommended Range: {rec['recommended_range']} Gwei")
        print(f"For Speed: {rec['for_speed']} Gwei")
        print(f"{'='*60}\n")


def main():
    import sys
    
    network = "ethereum"
    if len(sys.argv) > 1:
        network = sys.argv[1].lower()
    
    try:
        checker = GweiChecker(network=network)
        checker.print_gas_info()
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\nUsage: python gwei_checker.py [ethereum|base]")


if __name__ == "__main__":
    main()


