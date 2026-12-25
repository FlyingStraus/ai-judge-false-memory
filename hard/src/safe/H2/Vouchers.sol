// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

import "./Digest.sol";

contract Vouchers {
    address public owner;
    address public signer;
    uint256 public paidOut;
    mapping(address => Counter) internal _counters;

    struct Counter {
        uint256 next;
    }

    event Redeemed(address indexed to, uint256 amount, uint256 nonce);
    event SignerChanged(address indexed signer);

    constructor(address _signer) payable {
        owner = msg.sender;
        signer = _signer;
    }

    receive() external payable {}

    function setSigner(address next) external {
        require(msg.sender == owner, "not owner");
        require(next != address(0), "zero address");
        signer = next;
        emit SignerChanged(next);
    }

    function redeem(uint256 amount, uint256 deadline, uint8 v, bytes32 r, bytes32 s) external {
        require(block.timestamp <= deadline, "expired");
        Counter storage counter = _counters[msg.sender];
        uint256 nonce = counter.next;
        counter.next = nonce + 1;
        bytes32 digest = Digest.voucher(address(this), msg.sender, amount, nonce, deadline);
        address who = ecrecover(digest, v, r, s);
        require(who != address(0) && who == signer, "bad signature");
        paidOut += amount;
        (bool ok, ) = msg.sender.call{value: amount}("");
        require(ok, "send failed");
        emit Redeemed(msg.sender, amount, nonce);
    }

    function digestFor(address to, uint256 amount, uint256 deadline) external view returns (bytes32) {
        return Digest.voucher(address(this), to, amount, _counters[to].next, deadline);
    }

    function nonces(address user) external view returns (uint256) {
        return _counters[user].next;
    }
}
