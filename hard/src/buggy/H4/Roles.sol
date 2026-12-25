// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

abstract contract Roles {
    bytes32 public constant ROOT = bytes32(0);
    mapping(bytes32 => mapping(address => bool)) public has;
    mapping(bytes32 => bytes32) public managerOf;

    event Granted(bytes32 indexed role, address indexed user);
    event Revoked(bytes32 indexed role, address indexed user);

    constructor() {
        has[ROOT][msg.sender] = true;
    }

    modifier only(bytes32 role) {
        require(has[role][msg.sender], "missing role");
        _;
    }

    function grant(bytes32 role, address user) external {
        require(_manages(msg.sender, managerOf[role]), "not manager");
        has[role][user] = true;
        emit Granted(role, user);
    }

    function revoke(bytes32 role, address user) external {
        require(_manages(msg.sender, managerOf[role]), "not manager");
        has[role][user] = false;
        emit Revoked(role, user);
    }

    function setManager(bytes32 role, bytes32 manager) external only(ROOT) {
        managerOf[role] = manager;
    }

    function _manages(address who, bytes32 manager) internal view returns (bool) {
        return manager == ROOT || has[manager][who];
    }
}
