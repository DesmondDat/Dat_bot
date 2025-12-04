# OpenSea NFT Minting Script

Fast and free NFT minting script for OpenSea using lazy minting. Includes Gwei checker and contract verification tools.

## ⚠️ Security Warning

**NEVER commit your private key or sensitive information to GitHub!**

- Use environment variables for `PRIVATE_KEY`
- Add `.env` files to `.gitignore` (already included)
- Never share your private key publicly

## Features

- ✅ **Free Lazy Minting**: Off-chain minting (no gas fees until sale)
- ✅ **Fast Batch Minting**: Mint multiple NFTs quickly
- ✅ **Ethereum & Base Support**: Works on Ethereum and Base networks
- ✅ **Gas Price Monitoring**: Built-in Gwei checker with recommendations
- ✅ **Contract Verification**: Verify collection contracts before minting
- ✅ **Gas Limit Protection**: Optional max Gwei limit to avoid high fees

## Installation

### 1. Install Dependencies

**Windows (PowerShell):**
```powershell
pip install -r requirements.txt
```

**Linux/Mac:**
```bash
pip install -r requirements.txt
```

### 2. Set Environment Variables

**Git Bash (Windows) - Easy Way:**
```bash
source setup.sh
```
This interactive script will guide you through setting all variables.

**Git Bash (Windows) - Manual:**
```bash
export PRIVATE_KEY="your_private_key_here"
export NETWORK="ethereum"
export COLLECTION_ADDRESS="0x..."
export MAX_GWEI="50"
```

**Windows PowerShell:**
```powershell
$env:PRIVATE_KEY="your_private_key_here"
$env:NETWORK="ethereum"
$env:COLLECTION_ADDRESS="0x..."
$env:MAX_GWEI="50"
```

**Linux/Mac:**
```bash
export PRIVATE_KEY="your_private_key_here"
export NETWORK="ethereum"
export COLLECTION_ADDRESS="0x..."
export MAX_GWEI="50"
```

**Note for Git Bash users:** See `GITBASH_GUIDE.md` for detailed Git Bash instructions.

## Scripts

### 1. Main Minting Script (`opensea_mint.py`)

The main script for minting NFTs on OpenSea.

**Basic Usage:**
```python
from opensea_mint import OpenSeaMinter
import os

minter = OpenSeaMinter(
    private_key=os.getenv('PRIVATE_KEY'),
    network="ethereum",
    max_gwei=50
)

nfts = [
    {
        "name": "My NFT #1",
        "description": "First NFT",
        "image_url": "https://example.com/nft1.png",
        "attributes": [
            {"trait_type": "Color", "value": "Blue"}
        ],
        "price": "0.01"
    }
]

results = minter.batch_lazy_mint(
    collection_address="0x...",
    nfts=nfts,
    start_token_id=1
)
```

**Command Line (Git Bash / Linux / Mac):**
```bash
python opensea_mint.py
```

**Command Line (Windows PowerShell):**
```powershell
python opensea_mint.py
```

### 2. Gwei Checker (`gwei_checker.py`)

Check current gas prices and get recommended Gwei ranges.

**Usage (Git Bash / Linux / Mac):**
```bash
# Check Ethereum gas prices
python gwei_checker.py ethereum

# Check Base gas prices
python gwei_checker.py base
```

**Usage (Windows PowerShell):**
```powershell
# Check Ethereum gas prices
python gwei_checker.py ethereum

# Check Base gas prices
python gwei_checker.py base
```

**Output Example:**
```
============================================================
Gas Price Information - ETHEREUM
============================================================

Current Gas Price: 25.5 Gwei
Base Fee: 24.2 Gwei

Pending Transactions:
  Average: 26.1 Gwei
  Min: 20.0 Gwei
  Max: 35.0 Gwei

============================================================
Recommended Gwei Ranges
============================================================
Status: MEDIUM

Safe Low:  23 Gwei (may be slow)
Standard:  26 Gwei (recommended)
Fast:      29 Gwei (faster confirmation)
Fastest:   31 Gwei (maximum speed)

Recommended Range: 23-29 Gwei
For Speed: 31 Gwei
============================================================
```

### 3. Contract Checker (`contract_checker.py`)

Verify NFT collection contracts before minting.

**Usage (Git Bash / Linux / Mac):**
```bash
# Check contract on Ethereum
python contract_checker.py 0x1234... ethereum

# Check contract on Base
python contract_checker.py 0x1234... base
```

**Usage (Windows PowerShell):**
```powershell
# Check contract on Ethereum
python contract_checker.py 0x1234... ethereum

# Check contract on Base
python contract_checker.py 0x1234... base
```

**Output Example:**
```
============================================================
Contract Checker - ETHEREUM
============================================================

Address: 0x1234...
Valid Address: ✓
Is Contract: ✓
ERC721 NFT Contract: ✓

Contract Information:
  Name: My Awesome Collection
  Symbol: MAC
  Total Supply: 10000
  Owner: 0x5678...
============================================================
```

## How Lazy Minting Works

1. **Off-chain Creation**: NFT metadata is created off-chain (free)
2. **On-chain Only When Sold**: The NFT only goes on-chain when someone buys it
3. **No Gas Fees**: You don't pay gas fees until the NFT is sold
4. **Instant**: Fast creation without waiting for blockchain confirmation

## Networks

- **Ethereum**: Main Ethereum network
- **Base**: Base L2 network (lower fees)
- **Sepolia**: Testnet for testing

## Workflow Example

**Git Bash / Linux / Mac:**

1. **Set environment variables:**
   ```bash
   source setup.sh
   ```

2. **Check Gas Prices:**
   ```bash
   python gwei_checker.py ethereum
   ```

3. **Verify Collection Contract:**
   ```bash
   python contract_checker.py YOUR_COLLECTION_ADDRESS ethereum
   ```

4. **Mint NFTs:**
   ```bash
   python opensea_mint.py
   ```

**Windows PowerShell:**

1. **Set environment variables:**
   ```powershell
   $env:PRIVATE_KEY="your_key"
   $env:NETWORK="ethereum"
   $env:COLLECTION_ADDRESS="0x..."
   ```

2. **Check Gas Prices:**
   ```powershell
   python gwei_checker.py ethereum
   ```

3. **Verify Collection Contract:**
   ```powershell
   python contract_checker.py YOUR_COLLECTION_ADDRESS ethereum
   ```

4. **Mint NFTs:**
   ```powershell
   python opensea_mint.py
   ```

## Configuration

### Environment Variables

- `PRIVATE_KEY`: Your wallet private key (required)
- `NETWORK`: Network to use - "ethereum" or "base" (default: "ethereum")
- `COLLECTION_ADDRESS`: Your NFT collection contract address
- `MAX_GWEI`: Maximum Gwei to use (optional, prevents high gas fees)

### Gas Price Recommendations

Use the Gwei checker to determine appropriate gas prices:

- **Low (< 20 Gwei)**: Good time to mint, low fees
- **Medium (20-50 Gwei)**: Normal conditions
- **High (> 50 Gwei)**: Consider waiting or using Base network

## Important Notes

⚠️ **Security**: Never commit your private key to git or share it publicly.

⚠️ **Collection**: You need an existing collection contract address. Verify it first using `contract_checker.py`.

⚠️ **Gas Fees**: Lazy minting is free, but if you set `max_gwei`, the script will check gas prices before minting.

⚠️ **Rate Limits**: OpenSea API has rate limits. The script includes delays to avoid hitting limits.

## Troubleshooting

### "Invalid collection address"
- Verify the address using `contract_checker.py`
- Make sure you're using the correct network

### "Gas price too high"
- Check current gas prices with `gwei_checker.py`
- Increase `MAX_GWEI` or wait for lower gas prices
- Consider using Base network for lower fees

### "Failed to connect to network"
- Check your internet connection
- Try a different RPC URL
- Verify the network name is correct

### "Rate limit exceeded"
- Add longer delays between requests
- Reduce batch size
- Wait before retrying

## License

Free to use for personal and commercial projects.
