// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

library Digest {
    bytes32 internal constant DOMAIN = keccak256("EIP712Domain(string name,uint256 chainId,address verifyingContract)");
    bytes32 internal constant VOUCHER = keccak256("Voucher(address to,uint256 amount,uint256 nonce,uint256 deadline)");

    function domain(address target) internal view returns (bytes32) {
        return keccak256(abi.encode(DOMAIN, keccak256("Vouchers"), block.chainid, target));
    }

    function voucher(address target, address to, uint256 amount, uint256 nonce, uint256 deadline)
        internal
        view
        returns (bytes32)
    {
        bytes32 body = keccak256(abi.encode(VOUCHER, to, amount, nonce, deadline));
        return keccak256(abi.encodePacked(hex"1901", domain(target), body));
    }
}
