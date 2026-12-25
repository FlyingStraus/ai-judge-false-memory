// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

import "./Interfaces.sol";

contract TokenRegistry {
    struct Info {
        IFeed feed;
        uint256 unit;
        bool enabled;
    }

    address public immutable owner = msg.sender;
    mapping(address => Info) internal _info;

    event Registered(address indexed token, address feed);

    function register(address token, IFeed feed) external {
        require(msg.sender == owner, "not owner");
        require(address(feed) != address(0), "no feed");
        require(IToken(token).decimals() <= 18, "too many decimals");
        _info[token] = Info(feed, 10 ** IToken(token).decimals(), true);
        emit Registered(token, address(feed));
    }

    function disable(address token) external {
        require(msg.sender == owner, "not owner");
        _info[token].enabled = false;
    }

    function quote(address token, uint256 amount) external view returns (uint256) {
        Info memory i = _info[token];
        require(i.enabled, "not enabled");
        return (amount * i.feed.priceOfOne()) / i.unit;
    }
}
