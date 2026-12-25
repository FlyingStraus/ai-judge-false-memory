// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

abstract contract Accrual {
    uint256 public index;
    mapping(address => uint256) public seen;
    mapping(address => uint256) public owed;

    function _sharesOf(address user) internal view virtual returns (uint256);

    function _grow(uint256 amount, uint256 supply) internal {
        require(supply > 0, "no holders");
        index += (amount * 1e18) / supply;
    }

    function _settle(address user) internal {
        owed[user] += (_sharesOf(user) * (index - seen[user])) / 1e18;
        seen[user] = index;
    }
}
