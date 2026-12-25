// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

import "./Ops.sol";

contract Executor {
    using Ops for Ops.Op;

    address public immutable owner;
    uint256 public immutable delay;
    mapping(bytes32 => Ops.Op) public ops;

    event Proposed(bytes32 indexed id, address target, uint256 value);
    event Cancelled(bytes32 indexed id);
    event Executed(bytes32 indexed id);

    constructor(uint256 _delay) payable {
        owner = msg.sender;
        delay = _delay;
    }

    receive() external payable {}

    modifier onlyOwner() {
        require(msg.sender == owner, "not owner");
        _;
    }

    function idOf(address target, uint256 value, bytes calldata data, bytes32 salt) public pure returns (bytes32) {
        return keccak256(abi.encode(target, value, data, salt));
    }

    function propose(address target, uint256 value, bytes calldata data, bytes32 salt) external onlyOwner {
        bytes32 id = idOf(target, value, data, salt);
        ops[id].open(delay);
        emit Proposed(id, target, value);
    }

    function cancel(bytes32 id) external onlyOwner {
        ops[id].cancel();
        emit Cancelled(id);
    }

    function execute(address target, uint256 value, bytes calldata data, bytes32 salt) external {
        bytes32 id = idOf(target, value, data, salt);
        require(ops[id].ready(), "not ready");
        ops[id].state = Ops.State.Done;
        (bool ok, ) = target.call{value: value}(data);
        require(ok, "call failed");
        emit Executed(id);
    }
}
