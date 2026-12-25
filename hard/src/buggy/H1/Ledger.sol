// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

abstract contract Ledger {
    mapping(address => uint256) public stakeOf;
    uint256 public totalStake;

    event Staked(address indexed user, uint256 amount);
    event Moved(address indexed from, address indexed to, uint256 amount);
    event Left(address indexed user);

    function _add(address user, uint256 amount) internal {
        stakeOf[user] += amount;
        totalStake += amount;
        emit Staked(user, amount);
    }

    function _shift(address from, address to, uint256 amount) internal {
        stakeOf[from] -= amount;
        stakeOf[to] += amount;
        emit Moved(from, to, amount);
    }

    function _clear(address user) internal {
        totalStake -= stakeOf[user];
        stakeOf[user] = 0;
        emit Left(user);
    }
}
