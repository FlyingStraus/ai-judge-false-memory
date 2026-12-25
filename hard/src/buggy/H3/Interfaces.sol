// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

interface IToken {
    function decimals() external view returns (uint8);
    function transfer(address to, uint256 amount) external returns (bool);
    function transferFrom(address from, address to, uint256 amount) external returns (bool);
}

interface IFeed {
    function priceOfOne() external view returns (uint256);
}
