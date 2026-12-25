// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

library Ops {
    enum State {
        None,
        Pending,
        Cancelled,
        Done
    }

    struct Op {
        State state;
        uint64 eta;
    }

    function open(Op storage op, uint256 delay) internal {
        require(op.state == State.None, "exists");
        op.state = State.Pending;
        op.eta = uint64(block.timestamp + delay);
    }

    function cancel(Op storage op) internal {
        require(op.state == State.Pending, "not pending");
        op.state = State.Cancelled;
    }

    function ready(Op storage op) internal view returns (bool) {
        return op.state != State.Done && op.eta != 0 && block.timestamp >= op.eta;
    }
}
