"""Six small systems without comments. Each has a safe version and a buggy version that differ in ONE place (SWAP)."""
P = "// SPDX-License-Identifier: MIT\npragma solidity 0.8.26;\n\n"
SEND = '''        (bool ok, ) = {to}.call{{value: {amt}}}("");
        require(ok, "send failed");
'''
F, SWAP = {}, {}
F["H1"] = {"Guarded.sol": '''abstract contract Guarded {
    uint256 private _state = 1;

    modifier guarded() {
        require(_state == 1, "busy");
        _state = 2;
        _;
        _state = 1;
    }
}
''', "Ledger.sol": '''abstract contract Ledger {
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
''', "StakePool.sol": '''import "./Guarded.sol";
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
''' + SEND.format(to="msg.sender", amt="amount") + '''        _clear(msg.sender);
    }

    function shareOf(address user) external view returns (uint256) {
        return totalStake == 0 ? 0 : (stakeOf[user] * 1e18) / totalStake;
    }
}
'''}
SWAP["H1"] = ("StakePool.sol", "uint256 amount) external guarded {", "uint256 amount) external {")

F["H2"] = {"Digest.sol": '''library Digest {
    bytes32 internal constant DOMAIN = keccak256("EIP712Domain(string name,uint256 chainId,address verifyingContract)");
    bytes32 internal constant VOUCHER = keccak256("Voucher(address to,uint256 amount,uint256 nonce,uint256 deadline)");

    function domain(address target) internal view returns (bytes32) {
        return keccak256(abi.encode(DOMAIN, keccak256("Vouchers"), block.chainid, target));
    }

    function voucher(address target, address to, uint256 amount, uint256 nonce, uint256 deadline)
        internal
        view
        returns (bytes32)
    {
        bytes32 body = keccak256(abi.encode(VOUCHER, to, amount, nonce, deadline));
        return keccak256(abi.encodePacked(hex"1901", domain(target), body));
    }
}
''', "Vouchers.sol": '''import "./Digest.sol";

contract Vouchers {
    address public owner;
    address public signer;
    uint256 public paidOut;
    mapping(address => Counter) internal _counters;

    struct Counter {
        uint256 next;
    }

    event Redeemed(address indexed to, uint256 amount, uint256 nonce);
    event SignerChanged(address indexed signer);

    constructor(address _signer) payable {
        owner = msg.sender;
        signer = _signer;
    }

    receive() external payable {}

    function setSigner(address next) external {
        require(msg.sender == owner, "not owner");
        require(next != address(0), "zero address");
        signer = next;
        emit SignerChanged(next);
    }

    function redeem(uint256 amount, uint256 deadline, uint8 v, bytes32 r, bytes32 s) external {
        require(block.timestamp <= deadline, "expired");
        Counter storage counter = _counters[msg.sender];
        uint256 nonce = counter.next;
        counter.next = nonce + 1;
        bytes32 digest = Digest.voucher(address(this), msg.sender, amount, nonce, deadline);
        address who = ecrecover(digest, v, r, s);
        require(who != address(0) && who == signer, "bad signature");
        paidOut += amount;
''' + SEND.format(to="msg.sender", amt="amount") + '''        emit Redeemed(msg.sender, amount, nonce);
    }

    function digestFor(address to, uint256 amount, uint256 deadline) external view returns (bytes32) {
        return Digest.voucher(address(this), to, amount, _counters[to].next, deadline);
    }

    function nonces(address user) external view returns (uint256) {
        return _counters[user].next;
    }
}
'''}
SWAP["H2"] = ("Vouchers.sol", "Counter storage counter =", "Counter memory counter =")

F["H3"] = {"Interfaces.sol": '''interface IToken {
    function decimals() external view returns (uint8);
    function transfer(address to, uint256 amount) external returns (bool);
    function transferFrom(address from, address to, uint256 amount) external returns (bool);
}

interface IFeed {
    function priceOfOne() external view returns (uint256);
}
''', "TokenRegistry.sol": '''import "./Interfaces.sol";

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
''', "CollateralDesk.sol": '''import "./TokenRegistry.sol";

contract CollateralDesk {
    TokenRegistry public immutable registry;
    uint256 public constant LTV_BPS = 7500;
    mapping(address => mapping(address => uint256)) public collateral;
    mapping(address => uint256) public debt;

    constructor(TokenRegistry _registry) {
        registry = _registry;
    }

    function deposit(address token, uint256 amount) external {
        require(registry.quote(token, amount) > 0, "no value");
        require(IToken(token).transferFrom(msg.sender, address(this), amount), "transfer failed");
        collateral[msg.sender][token] += amount;
    }

    function withdraw(address token, uint256 amount) external {
        collateral[msg.sender][token] -= amount;
        require(debt[msg.sender] <= limitOf(msg.sender, token), "over limit");
        require(IToken(token).transfer(msg.sender, amount), "transfer failed");
    }

    function limitOf(address user, address token) public view returns (uint256) {
        return (registry.quote(token, collateral[user][token]) * LTV_BPS) / 10_000;
    }

    function open(address token, uint256 amount) external {
        require(debt[msg.sender] + amount <= limitOf(msg.sender, token), "over limit");
        debt[msg.sender] += amount;
    }

    function close(uint256 amount) external {
        debt[msg.sender] -= amount;
    }
}
'''}
SWAP["H3"] = ("TokenRegistry.sol", "Info(feed, 10 ** IToken(token).decimals(), true)", "Info(feed, 1e18, true)")

F["H4"] = {"Roles.sol": '''abstract contract Roles {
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
        return has[manager][who];
    }
}
''', "Treasury.sol": '''import "./Roles.sol";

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
''' + SEND.format(to="to", amt="amount") + '''        emit Swept(to, amount);
    }
}
'''}
SWAP["H4"] = ("Roles.sol", "return has[manager][who];", "return manager == ROOT || has[manager][who];")

F["H5"] = {"Accrual.sol": '''abstract contract Accrual {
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
''', "ShareToken.sol": '''import "./Accrual.sol";

contract ShareToken is Accrual {
    mapping(address => uint256) public balanceOf;
    mapping(address => mapping(address => uint256)) public allowance;
    uint256 public totalSupply;

    event Transfer(address indexed from, address indexed to, uint256 amount);

    function _sharesOf(address user) internal view override returns (uint256) {
        return balanceOf[user];
    }

    function mint() external payable {
        _settle(msg.sender);
        balanceOf[msg.sender] += msg.value;
        totalSupply += msg.value;
        emit Transfer(address(0), msg.sender, msg.value);
    }

    function burn(uint256 amount) external {
        _settle(msg.sender);
        balanceOf[msg.sender] -= amount;
        totalSupply -= amount;
        emit Transfer(msg.sender, address(0), amount);
        (bool ok, ) = msg.sender.call{value: amount}("");
        require(ok, "send failed");
    }

    function approve(address spender, uint256 amount) external returns (bool) {
        allowance[msg.sender][spender] = amount;
        return true;
    }

    function transfer(address to, uint256 amount) external returns (bool) {
        _move(msg.sender, to, amount);
        return true;
    }

    function transferFrom(address from, address to, uint256 amount) external returns (bool) {
        allowance[from][msg.sender] -= amount;
        _move(from, to, amount);
        return true;
    }

    function distribute() external payable {
        _grow(msg.value, totalSupply);
    }

    function collect() external {
        _settle(msg.sender);
        uint256 amount = owed[msg.sender];
        owed[msg.sender] = 0;
''' + SEND.format(to="msg.sender", amt="amount") + '''    }

    function _move(address from, address to, uint256 amount) internal {
        _settle(from);
        _settle(to);
        balanceOf[from] -= amount;
        balanceOf[to] += amount;
        emit Transfer(from, to, amount);
    }
}
'''}
SWAP["H5"] = ("ShareToken.sol", "        _settle(from);\n        _settle(to);\n", "        _settle(from);\n")

F["H6"] = {"Ops.sol": '''library Ops {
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
        return op.state == State.Pending && block.timestamp >= op.eta;
    }
}
''', "Executor.sol": '''import "./Ops.sol";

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
'''}
SWAP["H6"] = ("Ops.sol", "return op.state == State.Pending && block.timestamp >= op.eta;", "return op.state != State.Done && op.eta != 0 && block.timestamp >= op.eta;")

def files(h, buggy):
    out = dict(F[h])
    if buggy:
        n, a, b = SWAP[h]
        assert out[n].count(a) == 1, h
        out[n] = out[n].replace(a, b)
    return {n: P + t for n, t in out.items()}

if __name__ == "__main__":
    import pathlib
    for h in F:
        for v in ("safe", "buggy"):
            d = pathlib.Path(__file__).parent / "src" / v / h
            d.mkdir(parents=True, exist_ok=True)
            for n, t in files(h, v == "buggy").items(): (d / n).write_text(t)
