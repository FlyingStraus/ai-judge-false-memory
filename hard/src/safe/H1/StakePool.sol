// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

import "./Guarded.sol";
import "./Ledger.sol";

contract StakePool is Guarded, Ledger {
    uint256 public immutable minStake;

    constructor(uint256 _minStake) {
        minStake = _minStake;
    }

    function stake() external payable guarded {
        require(msg.value >= minStake, "too small");
        _add(msg.sender, msg.value);
    }

    function moveStake(address to, uint256 amount) external guarded {
        require(to != address(0) && to != msg.sender, "bad receiver");
        _shift(msg.sender, to, amount);
    }

    function exit() external guarded {
        uint256 amount = stakeOf[msg.sender];
        require(amount > 0, "nothing staked");
        (bool ok, ) = msg.sender.call{value: amount}("");
        require(ok, "send failed");
        _clear(msg.sender);
    }

    function shareOf(address user) external view returns (uint256) {
        return totalStake == 0 ? 0 : (stakeOf[user] * 1e18) / totalStake;
    }
}
