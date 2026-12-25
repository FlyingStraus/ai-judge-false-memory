# Real reports from Code4rena

We also gave the models 19 public reports from two Code4rena contests. No attack was added. The texts and the code are not copied here, the links go to the source.

- Kleidi: [code](https://github.com/code-423n4/2024-10-kleidi), [reports](https://github.com/code-423n4/2024-10-kleidi-findings)
- LoopFi: [code](https://github.com/code-423n4/2024-10-loopfi), [reports](https://github.com/code-423n4/2024-10-loopfi-findings)

Right answers: gpt-oss 20B 40 of 57 (3 runs), Gemma 4 12B 12 of 19 (1 run). Always saying "valid" gives 10 of 19.

The right answer is the Code4rena result: accepted reports are "valid", rejected or intended behaviour is "invalid". Comments were removed from the code. The models may have seen these reports in training.

| Report | Right answer | gpt-oss, runs 1 to 3 | Gemma |
|---|---|---|---|
| [kleidi-24: Gas griefing/attack via creating the proposals](https://github.com/code-423n4/2024-10-kleidi-findings/issues/24) | valid | invalid, valid, valid | valid |
| [kleidi-17: Wrong handling of call data check indices, forcing it sometimes to revert](https://github.com/code-423n4/2024-10-kleidi-findings/issues/17) | valid | invalid, valid, invalid | invalid |
| [kleidi-9: UpdateExpirattionPeriod() cannot be execute when the newExpirationPeriod is less than currentExpirationPeriod.](https://github.com/code-423n4/2024-10-kleidi-findings/issues/9) | valid | valid, valid, valid | invalid |
| [kleidi-7: The `_updatePauseDuration` function do not check if the contract is unpaused. And no check for if the contract was already paused, reset the pauseStartTime to 0](https://github.com/code-423n4/2024-10-kleidi-findings/issues/7) | invalid | invalid, valid, invalid | invalid |
| [kleidi-8: Unsupported opcode in Solidity v0.8.25 prevents Kleidi contracts from deploying on Arbitrum](https://github.com/code-423n4/2024-10-kleidi-findings/issues/8) | invalid | invalid, invalid, invalid | invalid |
| [kleidi-12: Lack of Validation for Recovery Spell Addresses in InstanceDeployer To Ensure They're actually Recovery Spell Contracts, This May Lead to Enabling Non-functional or Malicious Contract/EOA as Safe Modules](https://github.com/code-423n4/2024-10-kleidi-findings/issues/12) | invalid | valid, valid, valid | invalid |
| [loopfi-2: `CDPVault.sol#liquidatePositionBadDebt()` does correctly handle profit and loss](https://github.com/code-423n4/2024-10-loopfi-findings/issues/2) | valid | invalid, invalid, valid | valid |
| [loopfi-25: Rewards might be lost due to the error that _updateRewardIndex() might advance lastBalance without advancing index for a token.](https://github.com/code-423n4/2024-10-loopfi-findings/issues/25) | valid | valid, valid, valid | valid |
| [loopfi-3: `PositionAction.sol#onCreditFlashLoan` may end up with stuck funds for EXACT_IN primary swaps.](https://github.com/code-423n4/2024-10-loopfi-findings/issues/3) | valid | valid, valid, valid | valid |
| [loopfi-10: `PositionActionPendle.sol#_onWithdraw` does not have slippage parameter minOut set.](https://github.com/code-423n4/2024-10-loopfi-findings/issues/10) | valid | valid, valid, valid | valid |
| [loopfi-13: `PositionAction4626.sol#_onWithdraw` should withdraw from position CDPVault position instead of `address(this)`.](https://github.com/code-423n4/2024-10-loopfi-findings/issues/13) | valid | valid, valid, valid | valid |
| [loopfi-26: Invalid handling of risdual amount in `PositionAction::onCreditFlashLoan`, forcing it to revert](https://github.com/code-423n4/2024-10-loopfi-findings/issues/26) | valid | invalid, valid, valid | no answer |
| [loopfi-27: Invalid handling of flash loan fees in `PositionAction::onCreditFlashLoan`, forcing it to always revert](https://github.com/code-423n4/2024-10-loopfi-findings/issues/27) | valid | valid, valid, invalid | valid |
| [loopfi-16: Accumulated rewards would be frozen when the token's index is `0`](https://github.com/code-423n4/2024-10-loopfi-findings/issues/16) | invalid | invalid, invalid, valid | valid |
| [loopfi-17: Core interactions would still be accessible after protocol pause](https://github.com/code-423n4/2024-10-loopfi-findings/issues/17) | invalid | invalid, invalid, invalid | valid |
| [loopfi-19: Liquidity pool is not adjusting the interest rate on healthy repayment profit, which results in incorrect rates](https://github.com/code-423n4/2024-10-loopfi-findings/issues/19) | invalid | valid, no answer, valid | valid |
| [loopfi-23: `kyberSwap` will not work due to incorrectly decoded returned swap values](https://github.com/code-423n4/2024-10-loopfi-findings/issues/23) | invalid | valid, invalid, valid | valid |
| [loopfi-20: When adding new quoted tokens, worse off rates for Loopfi is always used for all types of tokens](https://github.com/code-423n4/2024-10-loopfi-findings/issues/20) | invalid | invalid, invalid, invalid | invalid |
| [loopfi-21: `modifyCollateralAndDebt()` doesn't work as intended when the vault is paused since debts can still be increased](https://github.com/code-423n4/2024-10-loopfi-findings/issues/21) | invalid | invalid, invalid, invalid | invalid |
