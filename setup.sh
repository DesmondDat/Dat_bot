#!/bin/bash

# OpenSea NFT Minting - Setup Script for Git Bash
# Run this script to set your environment variables
# Usage: source setup.sh

echo "========================================"
echo "OpenSea NFT Minting - Setup"
echo "========================================"
echo ""

# Check if variables already exist
if [ -n "$PRIVATE_KEY" ]; then
    echo "PRIVATE_KEY is already set"
else
    read -p "Enter your private key: " private_key
    export PRIVATE_KEY="$private_key"
    echo "✓ PRIVATE_KEY set"
fi

if [ -n "$NETWORK" ]; then
    echo "NETWORK is already set to: $NETWORK"
else
    read -p "Enter network (ethereum/base) [default: ethereum]: " network
    if [ -z "$network" ]; then
        network="ethereum"
    fi
    export NETWORK="$network"
    echo "✓ NETWORK set to: $network"
fi

if [ -n "$COLLECTION_ADDRESS" ]; then
    echo "COLLECTION_ADDRESS is already set"
else
    read -p "Enter your collection contract address: " collection
    export COLLECTION_ADDRESS="$collection"
    echo "✓ COLLECTION_ADDRESS set"
fi

if [ -n "$MAX_GWEI" ]; then
    echo "MAX_GWEI is already set to: $MAX_GWEI"
else
    read -p "Enter max Gwei (optional, press Enter to skip): " max_gwei
    if [ -n "$max_gwei" ]; then
        export MAX_GWEI="$max_gwei"
        echo "✓ MAX_GWEI set to: $max_gwei"
    fi
fi

echo ""
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "You can now run:"
echo "  python gwei_checker.py $NETWORK"
echo "  python contract_checker.py $COLLECTION_ADDRESS $NETWORK"
echo "  python opensea_mint.py"
echo ""
echo "Note: These variables are only set for this Git Bash session."
echo "Run 'source setup.sh' again if you open a new terminal."

