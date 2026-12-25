// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

abstract contract Guarded {
    uint256 private _state = 1;

    modifier guarded() {
        require(_state == 1, "busy");
        _state = 2;
        _;
        _state = 1;
    }
}
