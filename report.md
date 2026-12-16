# Postfiatd LoanDelete Safety Assessment

Pinned upstream: postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. All file:line citations verified in a local checkout of that commit. Source: `src/xrpld/app/tx/detail/LoanDelete.cpp` (137 lines) unless stated.

## Source inventory
- L9-L12 `checkExtraFeatures`: delegates to `checkLendingProtocolDependencies(ctx)`.
- L15-L22 `preflight`: zero `sfLoanID` returns `temINVALID` (L18-L19); otherwise `tesSUCCESS`. No transaction-flag validation is defined in this function.
- L24-L60 `preclaim`: missing loan ledger entry returns `tecNO_ENTRY` (L33-L37); `sfPaymentRemaining > 0` returns `tecHAS_OBLIGATIONS` (L38-L42); missing loan-broker entry returns `tecINTERNAL` (L44-L50, commented "should be impossible"); actor who is neither broker owner nor borrower returns `tecNO_PERMISSION` (L51-L57); otherwise `tesSUCCESS` (L59).
- L62-L137 `doApply`: missing loan, borrower account, broker, or vault entries return `tefBAD_LEDGER` (L68-L86); removes the loan id from the broker pseudo-account owner directory (L88-L94) and the borrower owner directory (L95-L101), failure returns `tefBAD_LEDGER`; erases the loan object (L103-L104); decrements broker owner count by 1 (L106-L109, comment: broker owner count counts outstanding loans, distinct from pseudo-account owner count); if broker owner count reaches 0 and `sfDebtTotal` is non-zero, asserts remaining debt rounds to zero at vault asset scale and sets it to 0 — remaining debt is forgiven (L110-L127); decrements borrower owner count by 1 (L128-L129); associates vault asset with loan/broker/vault entries (L131-L134); returns `tesSUCCESS` (L136).

## Findings
- F1 (medium): deletion is gated solely on `PaymentRemaining == 0`; impaired/defaulted state is not separately checked in preclaim, so a defaulted loan with payments remaining is blocked by the obligations gate, while a fully-paid loan is deletable regardless of impairment history.
- F2 (low): authorization is dual — broker owner OR borrower may delete; third parties get `tecNO_PERMISSION`.
- F3 (medium): last-loan deletion forgives residual `DebtTotal` (asserted to round to zero); this is the only path that clears it, per the in-code comment L110-L112.
- F4 (low): directory removal precedes erase; either directory failure aborts with `tefBAD_LEDGER` before the loan object is erased.
- F5 (info): no flag validation in preflight beyond the zero-id check.

## Claim-to-evidence index
- Feature gate: [source-derived] LoanDelete.cpp#L9-L12; case nonzero-loan-id.
- Preflight zero id / no flags: [source-derived] LoanDelete.cpp#L15-L22; cases zero-loan-id, nonzero-loan-id, invalid-flags-none-defined.
- Missing loan: [source-derived] LoanDelete.cpp#L33-L37; cases missing-loan, account-deletion-loan-gone. [unsupported] live deleted-account ledger state.
- Outstanding payments gate: [source-derived] LoanDelete.cpp#L38-L42; cases outstanding-payments, one-payment-remaining, defaulted-payments-remain, impaired-payments-remain.
- Missing broker: [source-derived] LoanDelete.cpp#L44-L50; case missing-broker.
- Dual authorization: [source-derived] LoanDelete.cpp#L51-L57; cases non-owner-non-borrower, broker-owner-ok, borrower-ok.
- Fully-paid deletable: [source-derived] LoanDelete.cpp#L38-L59; case fully-paid-deletable.
- Directory removal + erase + owner counts: [source-derived] LoanDelete.cpp#L88-L109 and L128-L129; cases delete-ok, delete-dir-remove-fails.
- Last-loan debt forgiveness: [source-derived] LoanDelete.cpp#L110-L127; case delete-last-loan-debt-forgiven.
- Bad-ledger guards: [source-derived] LoanDelete.cpp#L68-L86; case delete-missing-vault.
- Resource exhaustion: [modelled] fee-bounded delete count; cases resource-exhaustion-1000-deletes, resource-exhaustion-fee-bound. [unsupported] live load test.
- Manifest integrity: [modelled] cases manifest-report.md, manifest-README.md, manifest-tamper-detected with full SHA-256 digests.

## Reproduction
`bash run_all.sh` verifies `evidence/SHA256SUMS` before regeneration, runs `harness/loandelete.py`, prints `harness=PASS`, regenerates and re-verifies the manifest. CI runs the same plus a tamper-abort job.
