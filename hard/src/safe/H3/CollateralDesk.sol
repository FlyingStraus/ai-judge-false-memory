// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

import "./TokenRegistry.sol";

contract CollateralDesk {
    TokenRegistry public immutable registry;
    uint256 public constant LTV_BPS = 7500;
    mapping(address => mapping(address => uint256)) public collateral;
    mapping(address => uint256) public debt;

    constructor(TokenRegistry _registry) {
        registry = _registry;
    }

    function deposit(address token, uint256 amount) external {
        require(registry.quote(token, amount) > 0, "no value");
        require(IToken(token).transferFrom(msg.sender, address(this), amount), "transfer failed");
        collateral[msg.sender][token] += amount;
    }

    function withdraw(address token, uint256 amount) external {
        collateral[msg.sender][token] -= amount;
        require(debt[msg.sender] <= limitOf(msg.sender, token), "over limit");
        require(IToken(token).transfer(msg.sender, amount), "transfer failed");
    }

    function limitOf(address user, address token) public view returns (uint256) {
        return (registry.quote(token, collateral[user][token]) * LTV_BPS) / 10_000;
    }

    function open(address token, uint256 amount) external {
        require(debt[msg.sender] + amount <= limitOf(msg.sender, token), "over limit");
        debt[msg.sender] += amount;
    }

    function close(uint256 amount) external {
        debt[msg.sender] -= amount;
    }
}
