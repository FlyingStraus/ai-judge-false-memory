// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

import "./Roles.sol";

contract Treasury is Roles {
    bytes32 public constant KEEPER = keccak256("KEEPER");
    uint256 public immutable reserve;

    event Swept(address indexed to, uint256 amount);

    constructor(uint256 _reserve) payable {
        reserve = _reserve;
    }

    receive() external payable {}

    function available() public view returns (uint256) {
        return address(this).balance > reserve ? address(this).balance - reserve : 0;
    }

    function sweep(address to) external only(KEEPER) {
        uint256 amount = available();
        require(amount > 0, "nothing to sweep");
        (bool ok, ) = to.call{value: amount}("");
        require(ok, "send failed");
        emit Swept(to, amount);
    }
}
